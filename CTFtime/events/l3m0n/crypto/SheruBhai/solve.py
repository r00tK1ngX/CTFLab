#!/usr/bin/env python3
"""
SheruBhai (L3m0n CTF - Crypto) Solver
Vulnerability: ECDSA Nonce Leak via Python MT19937 PRNG Floats
Curve: NIST P-384 (secp384r1)
"""
import z3
import ast
import random
import time
from Crypto.PublicKey import ECC

# 1. Load Challenge Output
with open('src/output.txt') as f:
    lines = [line.strip() for line in f if line.strip()]

sigs_part1 = ast.literal_eval(lines[0])  # 14 pairs (r, s)
floats = ast.literal_eval(lines[1])      # 550 floats from random.random()
sigs_part2 = ast.literal_eval(lines[2])  # 5 pairs (r, s)
all_sigs = sigs_part1 + sigs_part2

print(f"[*] Loaded {len(sigs_part1)} + {len(sigs_part2)} = {len(all_sigs)} ECDSA signatures.")
print(f"[*] Loaded {len(floats)} MT19937 float outputs.")

# Curve parameters: NIST P-384
p384 = ECC._curves['P-384']
p = int(p384.p)
b = int(p384.b)
a = p - 3
Gx = int(p384.Gx)
Gy = int(p384.Gy)
n = int(p384.order)

# 2. MT19937 Constants & Z3 Modeling
N, M, MATRIX_A, UPPER_MASK, LOWER_MASK = 624, 397, 0x9908B0DF, 0x80000000, 0x7FFFFFFF

def z3_twist_inplace(mt):
    c_state = list(mt)
    for kk in range(N - M):
        y = (c_state[kk] & UPPER_MASK) | (c_state[kk + 1] & LOWER_MASK)
        mag01 = z3.If(y & 1 == 1, z3.BitVecVal(MATRIX_A, 32), z3.BitVecVal(0, 32))
        c_state[kk] = c_state[kk + M] ^ z3.LShR(y, 1) ^ mag01
    for kk in range(N - M, N - 1):
        y = (c_state[kk] & UPPER_MASK) | (c_state[kk + 1] & LOWER_MASK)
        mag01 = z3.If(y & 1 == 1, z3.BitVecVal(MATRIX_A, 32), z3.BitVecVal(0, 32))
        c_state[kk] = c_state[kk + (M - N)] ^ z3.LShR(y, 1) ^ mag01
    y = (c_state[N - 1] & UPPER_MASK) | (c_state[0] & LOWER_MASK)
    mag01 = z3.If(y & 1 == 1, z3.BitVecVal(MATRIX_A, 32), z3.BitVecVal(0, 32))
    c_state[N - 1] = c_state[M - 1] ^ z3.LShR(y, 1) ^ mag01
    return c_state

def z3_temper(y):
    y = y ^ (z3.LShR(y, 11))
    y = y ^ ((y << 7) & 0x9D2C5680)
    y = y ^ ((y << 15) & 0xEFC60000)
    y = y ^ (z3.LShR(y, 18))
    return y

# 3. Solve MT19937 State from Floats
print("[*] Reconstructing MT19937 internal state via Z3 SMT solver...")
s = z3.Solver()
state = [z3.BitVec(f's_{i}', 32) for i in range(624)]
curr_state = list(state)
idx = 0

for f_val in floats:
    val = int(f_val * (1 << 53))
    a_f, b_f = val >> 26, val & ((1 << 26) - 1)
    if idx == 624:
        curr_state = z3_twist_inplace(curr_state)
        idx = 0
    s.add(z3.LShR(z3_temper(curr_state[idx]), 5) == a_f)
    idx += 1
    if idx == 624:
        curr_state = z3_twist_inplace(curr_state)
        idx = 0
    s.add(z3.LShR(z3_temper(curr_state[idx]), 6) == b_f)
    idx += 1

t0 = time.time()
if s.check() == z3.sat:
    print(f"[+] MT19937 State solved successfully in {time.time()-t0:.2f}s!")
    m = s.model()
    rec_state = [m.evaluate(state[i]).as_long() for i in range(624)]
    
    rng = random.Random()
    rng.setstate((3, tuple(rec_state + [0]), None))
    # Advance past 550 floats
    for f_val in floats:
        rng.random()
    print("[+] Cloned PRNG synchronized with target environment!")
else:
    print("[-] Failed to solve MT19937 state.")
