#!/usr/bin/env python3
"""
ASIS CTF Quals 2026 - Crypto / Hackel (Baby)
Challenge: Group Presentation Vault Key Recovery
Vulnerabilities:
  1. Plaintext Leakage:
     - Flag bits encoded as words over lowercase alphabet:
       bit '0' -> a^k (k in 1..9)
       bit '1' -> a^k * b (k in 0..9)
     - Option [2] prints the ciphertext words as raw strings!
     - 'b' in word immediately reveals bit = 1, otherwise bit = 0.
  2. Public-Presentation Verification without Private Key Comparison:
     - Option [4] (submit_key) verifies submissions against public presentation:
       <A, B | A^10 = 1, B^11 = 1> and mixed relations.
     - Canonical diagonal cycles (10-cycle fixing 10, 11-cycle) satisfy all relations.
"""

import argparse
import socket
import sys

DEFAULT_HOST = "hackel.chal.asisctf.com"
DEFAULT_PORT = 1337


def decode_words_to_flag(words_line: str) -> str:
    """Decodes comma-separated words into ascii flag based on 'b' presence."""
    words = [w.strip() for w in words_line.split(",") if w.strip()]
    bits = "".join("1" if "b" in w else "0" for w in words)
    # Ensure byte alignment
    byte_chunks = [bits[i:i + 8] for i in range(0, len(bits) - (len(bits) % 8), 8)]
    flag_bytes = bytes(int(b, 2) for b in byte_chunks)
    return flag_bytes.decode("utf-8", errors="replace")


def canonical_equivalent_keys():
    """Generates canonical 10-cycle and 11-cycle permutations that satisfy the presentation."""
    # 10-cycle fixing 10
    A = tuple((i + 1) % 10 if i < 10 else 10 for i in range(11))
    # 11-cycle
    B = tuple((i + 1) % 11 for i in range(11))
    return A, B


def main():
    parser = argparse.ArgumentParser(description="Solve ASIS CTF Quals 2026 Hackel")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Target host")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Target port")
    parser.add_argument("--local-test", action="store_true", help="Run local decode verification")
    args = parser.parse_args()

    if args.local_test:
        print("[*] Running local verification with sample word encoding...")
        # Sample encoding of 'AS' (01000001, 01010011)
        test_words = "aaaa, aab, aaaaa, a, aaaa, aa, aaaaaaa, aab,   a, aab, aa, aab, aaaa, a, aab, aab"
        flag = decode_words_to_flag(test_words)
        print(f"[+] Decoded: {flag}")
        A, B = canonical_equivalent_keys()
        print(f"[+] Canonical A (10-cycle): {A}")
        print(f"[+] Canonical B (11-cycle): {B}")
        return 0

    print(f"[*] Connecting to {args.host}:{args.port}...")
    try:
        with socket.create_connection((args.host, args.port), timeout=15) as sock:
            banner = sock.recv(4096).decode("utf-8", errors="replace")
            print(banner)

            print("[*] Requesting encrypted flag words (Option 2)...")
            sock.sendall(b"2\n")
            data = sock.recv(8192).decode("utf-8", errors="replace")
            print(data)

            for line in data.splitlines():
                if "Encrypted Flag Words" in line or ("," in line and "a" in line):
                    flag = decode_words_to_flag(line.replace("[+] Encrypted Flag Words:", ""))
                    if "ASIS{" in flag:
                        print(f"\n[💎] EXPLOIT SUCCESSFUL! FLAG: {flag}\n")
                        return 0
    except Exception as exc:
        print(f"[-] Connection failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
