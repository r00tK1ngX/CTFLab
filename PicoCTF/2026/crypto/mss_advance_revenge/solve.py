#!/usr/bin/env python3
"""
MSS_ADVANCE Revenge  --  picoCTF 2026 (Crypto, 400 pts)
One-shot solver:  python3 solve.py

  src/output.txt   -> parsed (p, 20 shares, enc_flag)
  solve.sage       -> run under SageMath (LLL) to recover the 30 coefficients
  here             -> re-verify shares + SHA-256 chain, AES-256-CBC decrypt flag

Requires: SageMath on PATH (`sage`), pycryptodome.
"""
import ast
import json
import hashlib
import re
import subprocess
import sys
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

HERE = Path(__file__).resolve().parent
N = 30
M = 20


def parse_output(txt: str):
    """Parse the real chall.py printout:
        p = <int>
        pairs = [(x, y), ...]
        enc_flag = ('<iv hex>', '<ct hex>')
    Also tolerates `shares = [...]` and a single concatenated hex string.
    """
    p = int(re.search(r"^\s*p\s*=\s*(\d+)", txt, re.M).group(1))
    m = re.search(r"^\s*(?:pairs|shares)\s*=\s*(\[.*?\])\s*$", txt, re.M | re.S)
    shares = ast.literal_eval(m.group(1))
    raw = re.search(r"^\s*enc_flag\s*=\s*(.+?)\s*$", txt, re.M).group(1)
    if raw.startswith("("):
        ivh, cth = ast.literal_eval(raw)
        iv, ct = bytes.fromhex(ivh), bytes.fromhex(cth)
    else:
        h = re.search(r"([0-9a-fA-F]+)", raw).group(1)
        iv, ct = bytes.fromhex(h[:32]), bytes.fromhex(h[32:])
    return p, shares, iv, ct


def main():
    # optional: path to the output.txt you downloaded from YOUR instance
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "src" / "output.txt"
    txt = src.read_text()
    print(f"[*] instance data: {src}")
    p, shares, iv, ct = parse_output(txt)
    print(f"[*] p = {p.bit_length()}-bit prime, {len(shares)} shares published, "
          f"ct = {len(ct)} bytes (iv={iv.hex()})")
    assert len(shares) == M

    # 1) lattice attack (Sage)
    (HERE / "data.json").write_text(json.dumps(
        {"p": str(p), "pairs": [[str(x), str(y)] for x, y in shares]}))
    print("[*] running SageMath LLL ...")
    r = subprocess.run(["sage", "-python", "solve.sage"], cwd=HERE,
                       capture_output=True, text=True, timeout=600)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        sys.exit("[!] sage step failed")
    coeffs = [int(x) for x in json.loads(re.search(r"COEFFS_JSON=(\[.*\])", r.stdout).group(1))]
    assert len(coeffs) == N

    # 2) independent re-verification
    assert all(0 <= c < 2 ** 256 for c in coeffs), "coefficients are not 256-bit"
    assert all(sum(coeffs[j] * pow(x, N - 1 - j, p) for j in range(N)) % p == y
               for x, y in shares), "shares do not check out"
    chain = all(hashlib.sha256(coeffs[i].to_bytes(32, "big")).digest()
                == coeffs[i + 1].to_bytes(32, "big") for i in range(N - 1))
    assert chain, "SHA-256 chain broken"
    print(f"[+] shares OK, SHA-256 chain OK ({N - 1} links)")

    # 3) MASTER_KEY = c[0]  ->  AES-256-CBC decrypt
    key = coeffs[0].to_bytes(32, "big")
    flag = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16).decode()
    assert hashlib.sha256(flag.encode()).digest() == key, "sha256(flag) != MASTER_KEY"

    print(f"[+] sha256(flag) == MASTER_KEY  (closes the loop)")
    print(f"[+] FLAG: {flag}")
    (HERE / "flag.txt").write_text(flag + "\n")


if __name__ == "__main__":
    main()
