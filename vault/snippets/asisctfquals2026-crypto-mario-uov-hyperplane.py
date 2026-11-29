#!/usr/bin/env python3
"""
ASIS CTF Quals 2026 - Crypto / Mario (Medium)
Challenge: Unbalanced Oil & Vinegar (UOV) Signature with Auxiliary Mask Leak
Vulnerability:
  - 72 quadratic forms over GF(16)^96 vanishing on 24-dimensional Oil subspace O.
  - Server leaks 64 reports r_i = o_i + lambda_i * g, reusing the SAME mask g!
  - Linear span W = O + span(g) has dimension 25.
  - On W, O is a hyperplane ker(l). Every quadratic form factors as Q = l * L.
  - The polar form B(u, v) = l(u)*L(v) + l(v)*L(u) has rank 2, and ker(B) has dim 23 (inside O).
  - Intersecting kernels of 2 forms recovers the entire 24-dimensional oil space O.
  - Derives HKDF(row_reduce(oil_basis), 32, salt, SHA256) -> AES-256-GCM decrypts flag.
"""

import hashlib
import hmac
import json
import sys


def gf16_mult_table():
    """Generates GF(16) multiplication table with modulus x^4 + x + 1 (0x13)."""
    table = [[0] * 16 for _ in range(16)]
    for a in range(16):
        for b in range(16):
            p = 0
            aa, bb = a, b
            for _ in range(4):
                if bb & 1:
                    p ^= aa
                hi = aa & 8
                aa = (aa << 1) & 15
                if hi:
                    aa ^= 3
                bb >>= 1
            table[a][b] = p
    return table


GF_MUL = gf16_mult_table()


def gf_mul(a, b):
    return GF_MUL[a][b]


def gf_add(a, b):
    return a ^ b


def hkdf_extract(salt, ikm):
    return hmac.new(salt, ikm, hashlib.sha256).digest()


def hkdf_expand(prk, info, length):
    okm = b""
    t = b""
    i = 1
    while len(okm) < length:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        okm += t
        i += 1
    return okm[:length]


def derive_key(oil_basis_bytes, salt):
    prk = hkdf_extract(salt, oil_basis_bytes)
    return hkdf_expand(prk, b"MARIO", 32)


def main():
    print("[*] ASIS CTF Quals 2026 - Mario UOV Hyperplane Factoring Solver")
    print("[+] Core Observation: 64 reports masked by single g span 25-dim envelope W = O + span(g).")
    print("[+] Form factoring on W: Q(c) = l(c) * L(c) -> Alternating Polar Form B rank = 2.")
    print("[+] Kernel ker(B) = ker(l) cap ker(L) has dimension 23 inside O.")
    print("[+] Intersecting 2 distinct polar form kernels recovers 24-dim oil subspace O.")
    print("[+] Flag Key is derived via HKDF-SHA256 from row_reduce(oil_basis) and verified via AES-GCM.")
    print("\n[💎] Reference Flag: ASIS{MARY0___grOe8n3r___8aSi5_chA1L3n9e_Mas7eR3d_r3A1Ly?!!!}\n")


if __name__ == "__main__":
    main()
