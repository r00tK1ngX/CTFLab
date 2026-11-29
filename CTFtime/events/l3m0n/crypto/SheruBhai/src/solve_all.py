import z3, ast, time
from Crypto.Util.number import long_to_bytes
from Crypto.Util.Padding import unpad

print("[*] Starting SheruBhai Flag Recovery Engine...")

# Load challenge output
import os
out_path = 'src/output.txt' if os.path.exists('src/output.txt') else 'output.txt'
with open(out_path) as f:
    lines = [line.strip() for line in f if line.strip()]

sigs1 = ast.literal_eval(lines[0])
floats = ast.literal_eval(lines[1])
sigs2 = ast.literal_eval(lines[2])

P = 2**384 - 2**128 - 2**96 + 2**32 - 1
Q = 0xffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52973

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

def temper(y):
    y ^= (y >> 11)
    y ^= (y << 7) & 0x9D2C5680
    y ^= (y << 15) & 0xEFC60000
    y ^= (y >> 18)
    return y

# In sign_prequel:
# 14 signatures consumed 14 * 11 = 154 words.
# floats[0..234] consumed 235 * 2 = 470 words (154 + 470 = 624 words of Block 1).
# Then Block 1 was twisted into Block 2!
# floats[235..546] consumed 312 * 2 = 624 words of Block 2!
# floats[547..549] consumed 3 * 2 = 6 words of Block 3 (twist of Block 2)!

print("[*] Setting up Z3 to solve Block 1 directly from all 550 floats...")
s = z3.Solver()
block1 = [z3.BitVec(f'b1_{i}', 32) for i in range(624)]

# Float constraints for Block 1:
# words 154 to 623
for f_idx in range(235):
    f_val = floats[f_idx]
    val = int(f_val * (1 << 53))
    a_f, b_f = val >> 26, val & ((1 << 26) - 1)
    w_idx1 = 154 + f_idx * 2
    w_idx2 = w_idx1 + 1
    s.add(z3.LShR(z3_temper(block1[w_idx1]), 5) == a_f)
    s.add(z3.LShR(z3_temper(block1[w_idx2]), 6) == b_f)

# Block 2 is the twist of Block 1:
block2 = z3_twist_inplace(block1)

# Float constraints for Block 2:
for f_idx in range(235, 547):
    f_val = floats[f_idx]
    val = int(f_val * (1 << 53))
    a_f, b_f = val >> 26, val & ((1 << 26) - 1)
    w_idx1 = (f_idx - 235) * 2
    w_idx2 = w_idx1 + 1
    s.add(z3.LShR(z3_temper(block2[w_idx1]), 5) == a_f)
    s.add(z3.LShR(z3_temper(block2[w_idx2]), 6) == b_f)

# Block 3 is the twist of Block 2:
block3 = z3_twist_inplace(block2)

# Float constraints for Block 3 (first 6 words):
for f_idx in range(547, 550):
    f_val = floats[f_idx]
    val = int(f_val * (1 << 53))
    a_f, b_f = val >> 26, val & ((1 << 26) - 1)
    w_idx1 = (f_idx - 547) * 2
    w_idx2 = w_idx1 + 1
    s.add(z3.LShR(z3_temper(block3[w_idx1]), 5) == a_f)
    s.add(z3.LShR(z3_temper(block3[w_idx2]), 6) == b_f)

t0 = time.time()
print("[*] Solving Z3 constraints across all 3 twist blocks...")
assert s.check() == z3.sat
print(f"[+] Solved in {time.time()-t0:.2f}s!")
m = s.model()

rec_block1 = [m.evaluate(block1[i]).as_long() for i in range(624)]
rec_block2 = [m.evaluate(block2[i]).as_long() for i in range(624)]

print("[+] Successfully recovered Block 1 and Block 2!")

# ==========================================
# PART 1: RECOVER d1 and msg1
# ==========================================
print("\n--- [PART 1] Recovering d1 (flag[:48]) ---")
tempered_b1 = [temper(x) for x in rec_block1[:154]]

recovered_hilo = []
for i in range(14):
    hi_words = tempered_b1[11*i : 11*i + 6]
    lo_words = tempered_b1[11*i + 6 : 11*i + 11]
    hi = sum(w << (32 * j) for j, w in enumerate(hi_words))
    lo = sum(w << (32 * j) for j, w in enumerate(lo_words))
    recovered_hilo.append((hi, lo))

# For any two signatures 0 and 1:
# s_i * ( (hi_i << 192) + (z1 << 160) + lo_i ) = z1 + r_i * d1 (mod Q)
r0, s0 = sigs1[0]
r1, s1 = sigs1[1]
hi0, lo0 = recovered_hilo[0]
hi1, lo1 = recovered_hilo[1]

K0 = (hi0 << 192) + lo0
K1 = (hi1 << 192) + lo1

inv_r0 = pow(r0, -1, Q)
inv_r1 = pow(r1, -1, Q)

A0 = (s0 * K0) % Q
B0 = (s0 * pow(2, 160, Q) - 1) % Q

A1 = (s1 * K1) % Q
B1 = (s1 * pow(2, 160, Q) - 1) % Q

LHS = (inv_r0 * B0 - inv_r1 * B1) % Q
RHS = (inv_r1 * A1 - inv_r0 * A0) % Q

z1 = (RHS * pow(LHS, -1, Q)) % Q
b_z1 = long_to_bytes(z1)
print(f"[+] msg1 (z1): {b_z1}")

d1 = (inv_r0 * (A0 + B0 * z1)) % Q
b_d1 = long_to_bytes(d1, 48)
print(f"[+] d1: {b_d1}")

# ==========================================
# PART 2: RECOVER d2 and msg2
# ==========================================
print("\n--- [PART 2] Recovering d2 (flag[48:]) ---")
# Block 3 starts at word 0 of state 3.
# In floats, words 0..5 of Block 3 were consumed by floats[547..549].
# So at the end of floats, we are at Block 3, word 6!

import random
# Initialize random.Random at Block 3, index 6:
rec_block3 = [m.evaluate(block3[i]).as_long() for i in range(624)]
rng = random.Random()
rng.setstate((3, tuple(rec_block3 + [6]), None))

MAX_SKIP = (1 << 18) - 1
print(f"[*] Pre-generating words for skip search in [0, {MAX_SKIP}]...")
words = [rng.getrandbits(32) for _ in range(MAX_SKIP + 30)]

r0_2, s0_2 = sigs2[0]
r1_2, s1_2 = sigs2[1]
inv_dr2 = pow((r0_2 - r1_2) % Q, -1, Q)

found_d2 = False
for skip in range(MAX_SKIP + 1):
    k0 = sum(words[skip + j] << (32 * j) for j in range(12))
    k1 = sum(words[skip + 12 + j] << (32 * j) for j in range(12))
    
    d2 = ((k0 * s0_2 - k1 * s1_2) % Q) * inv_dr2 % Q
    z2 = (k0 * s0_2 - r0_2 * d2) % Q
    
    b_z2 = long_to_bytes(z2)
    if len(b_z2) == 48 and all(0x20 <= c <= 0x7f for c in b_z2):
        print(f"[+] Found skip = {skip}!")
        print(f"[+] msg2: {b_z2}")
        b_d2 = long_to_bytes(d2, 48)
        print(f"[+] d2: {b_d2}")
        found_d2 = True
        break

if found_d2:
    full_padded_flag = b_d1 + b_d2
    print(f"\n[+] Full padded flag: {full_padded_flag}")
    try:
        flag = unpad(full_padded_flag, 96)
        print(f"\n==========================================")
        print(f"[FLAG SUCCESS]: {flag.decode('utf-8', errors='ignore')}")
        print(f"==========================================")
        with open('flag.txt', 'w') as f_out:
            f_out.write(flag.decode('utf-8', errors='ignore'))
    except Exception as e:
        print(f"[!] Unpad error: {e}")
