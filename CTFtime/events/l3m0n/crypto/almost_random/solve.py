#!/usr/bin/env python3
"""
Almost Random - l3m0nCTF 2026 (Crypto)

Loi: AES-256-CTR voi nonce CO DINH (8 byte 0x00) cho MOI message.
CTR bien AES thanh stream cipher: C = P ^ keystream(nonce||counter).
Nonce + counter giong nhau o moi message => keystream bi tai su dung
(many-time pad). 4 message dau la plaintext da biet (lay tu challenge.py),
nen keystream = ct[i] ^ pt[i]; flag = ct[4] ^ keystream.

Chay: python3 solve.py   (chi can stdlib)
"""
import re

SRC = "src/output.txt"

KNOWN = {
    0: b"SYSTEM: Server started at 2024-01-15T08:00:00Z",
    1: b"SYSTEM: Authentication successful for user admin",
    2: b"SYSTEM: Backup job finished with status SUCCESS",
    3: b"SYSTEM: Config update applied to all nodes OK!!",
}


def load_cts(path=SRC):
    cts = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"ct\[(\d+)\] = ([0-9a-fA-F]+)", line.strip())
        if m:
            cts[int(m.group(1))] = bytes.fromhex(m.group(2))
    return cts


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def main():
    cts = load_cts()
    assert set(KNOWN) <= set(cts) and 4 in cts, "thieu du lieu"

    # 1. Keystream tu tung known-plaintext, kiem tra chung phai TRUNG NHAU
    streams = {i: xor(cts[i], KNOWN[i]) for i in KNOWN}
    ref = streams[0]
    for i, ks in streams.items():
        n = min(len(ks), len(ref))
        assert ks[:n] == ref[:n], f"keystream message {i} KHONG trung -> gia thiet sai"
    print(f"[+] Keystream reuse confirmed tren {len(ref)} byte")
    print(f"    ks[0:16] = {ref[:16].hex()}")

    # 2. Flag = ct[4] ^ keystream
    flag = xor(cts[4], ref)
    print(f"[+] ct[4] len = {len(cts[4])}")

    # 3. Kiem tra nguoc: ma hoa lai phai ra dung ct[4]
    assert xor(flag, ref[:len(cts[4])]) == cts[4]
    flag_s = flag.decode()
    assert flag_s.startswith("L3m0n{") and flag_s.endswith("}")

    print(f"[+] FLAG: {flag_s}")
    return flag_s


if __name__ == "__main__":
    main()
