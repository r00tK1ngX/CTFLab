#!/usr/bin/env python3
"""
Solver for 'Chrono I' [Cryptography - 69 pts]
Event: CSS CTF 2026: Return of Nexus
Author: r00tK1ngX (Team: DTU_CTF)

Vulnerability / Core Insight:
- Message given: 2026/09/21 14:35:07 - "As always, The time is always the key to unlock it"
- Ciphertext: ESUITO{gwfvb_xejqnf_nimgt_b_whhrlv}
- Known plaintext prefix: CSSCTF{...}
- Analyzing shift between Ciphertext and Plaintext:
    E (4)  - C (2)  = 2  ('2')
    S (18) - S (18) = 0  ('0')
    U (20) - S (18) = 2  ('2')
    I (8)  - C (2)  = 6  ('6')
    T (19) - T (19) = 0  ('0')
    O (14) - F (5)  = 9  ('9')
- The shift key is the sequence of digits from the timestamp: "20260921143507" cycling over alphabetic characters.
- Non-alphabetic characters (e.g. '{', '_', '}') do not advance the key index.
- Decrypted flag: CSSCTF{every_second_hides_a_secret}.
"""

CIPHERTEXT = "ESUITO{gwfvb_xejqnf_nimgt_b_whhrlv}"
TIMESTAMP_KEY = "20260921143507"

def decrypt(ct: str, key_digits: str) -> str:
    pt = []
    key_idx = 0
    for c in ct:
        if c.isupper():
            shift = int(key_digits[key_idx % len(key_digits)])
            pt.append(chr((ord(c) - ord('A') - shift) % 26 + ord('A')))
            key_idx += 1
        elif c.islower():
            shift = int(key_digits[key_idx % len(key_digits)])
            pt.append(chr((ord(c) - ord('a') - shift) % 26 + ord('a')))
            key_idx += 1
        else:
            pt.append(c)
    return ''.join(pt)

def solve():
    flag = decrypt(CIPHERTEXT, TIMESTAMP_KEY)
    print(f"[+] Flag captured: {flag}")
    return flag

if __name__ == "__main__":
    solve()
