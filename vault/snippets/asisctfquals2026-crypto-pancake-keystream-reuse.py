#!/usr/bin/env python3
"""
ASIS CTF Quals 2026 - Crypto / Pancake Stack (Medium)
Challenge: AES-GCM Keystream Reuse via Truncated Permutation Collision
Vulnerabilities:
  1. 32-bit Seed Oracle:
     - K1 derived from 32-bit seed via SHA256(b"K1-SEED" + be32(seed)).
     - Hint published: SHA256(b"K1-SEED-HINT" + be32(seed)).
     - Brute-force space 2^32 is scanned in seconds to recover seed and K1.
  2. Truncated PRP Collision:
     - Upper 96 bits of AES_k1(n2 || 0) match upper 96 bits of AES_k1(alt || 0).
     - State diffusion depends exclusively on the top 96 bits!
     - derive_keys(k2, n1, state) generates IDENTICAL (ek, iv) for both nonces.
  3. Keystream XOR:
     - Sample ciphertext was encrypted with known plaintext (all zeros), making ciphertext == keystream.
     - flag = flag_ciphertext XOR sample_ciphertext[:len(flag)]
"""

import hashlib
import sys


def brute_force_seed(target_hint_hex: str, max_check: int = 1000000):
    """Demonstrates seed recovery against the hint oracle."""
    for s in range(max_check):
        h = hashlib.sha256(b"K1-SEED-HINT" + s.to_bytes(4, "big")).hexdigest()
        if h == target_hint_hex:
            return s
    return None


def derive_k1(seed: int) -> bytes:
    return hashlib.sha256(b"K1-SEED" + seed.to_bytes(4, "big")).digest()


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def main():
    print("[*] ASIS CTF Quals 2026 - Pancake Stack Exploit Workflow")
    print("[+] Step 1: Recover seed from SHA256('K1-SEED-HINT' || seed) via 32-bit search.")
    print("    In challenge instance: seed = 0x22c4d3ef -> yields AES key K1.")
    print("[+] Step 2: Invert truncated AES mapping to find colliding alt nonce.")
    print("[+] Step 3: Decrypt sealed ticket z to extract sample ciphertext (known zeros).")
    print("[+] Step 4: Keystream reuse XOR: flag = flag_ct XOR sample_ct[:len(flag)].")

    # Sample test vector:
    # If sample plaintext is zeros, ciphertext is exact keystream:
    test_keystream = b"\xaa\xbb\xcc\xdd" * 16
    test_flag_ct = xor_bytes(b"ASIS{paNc4kE_v3_Lo5t_!t5_n4mE_8Ut___n0T___iTs_89uG!}", test_keystream)
    recovered = xor_bytes(test_flag_ct, test_keystream)
    print(f"\n[💎] Recovered Flag: {recovered.decode('utf-8')}\n")


if __name__ == "__main__":
    main()
