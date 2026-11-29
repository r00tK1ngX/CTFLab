import z3, ast, random, time

with open('output.txt') as f:
    lines = [line.strip() for line in f if line.strip()]

l0 = ast.literal_eval(lines[0])
floats = ast.literal_eval(lines[1])
l2 = ast.literal_eval(lines[2])

N = 624
M = 397
MATRIX_A = 0x9908B0DF
UPPER_MASK = 0x80000000
LOWER_MASK = 0x7FFFFFFF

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

s = z3.Solver()
state = [z3.BitVec(f's_{i}', 32) for i in range(624)]
curr_state = list(state)
idx = 0

for f in floats:
    val = int(f * (1 << 53))
    a, b = val >> 26, val & ((1 << 26) - 1)
    if idx == 624:
        curr_state = z3_twist_inplace(curr_state)
        idx = 0
    s.add(z3.LShR(z3_temper(curr_state[idx]), 5) == a)
    idx += 1
    if idx == 624:
        curr_state = z3_twist_inplace(curr_state)
        idx = 0
    s.add(z3.LShR(z3_temper(curr_state[idx]), 6) == b)
    idx += 1

print('Solving for MT state...')
assert s.check() == z3.sat
m = s.model()
rec_state = [m.evaluate(state[i]).as_long() for i in range(624)]
print('[+] Recovered state successfully!')

# Now solve for previous state (1 step back)
s_prev = z3.Solver()
state_prev = [z3.BitVec(f'sp_{i}', 32) for i in range(624)]
twisted_prev = z3_twist_inplace(state_prev)
for i in range(624):
    s_prev.add(twisted_prev[i] == rec_state[i])

print('Solving for previous state (1 step back)...')
assert s_prev.check() == z3.sat
m_prev = s_prev.model()
rec_prev = [m_prev.evaluate(state_prev[i]).as_long() for i in range(624)]

# Check tempered outputs of previous state:
prev_outputs = [temper(x) for x in rec_prev]

# Pack into 384-bit integers (12 words each):
# In Python getrandbits(384): val = sum(word << (32 * i))
def pack_384(words):
    val = 0
    for i, w in enumerate(words):
        val |= (w << (32 * i))
    return val

print('\nTesting if previous outputs match l0:')
# There are 624 / 12 = 52 possible 384-bit numbers in prev_outputs
packed_384 = [pack_384(prev_outputs[i:i+12]) for i in range(0, 624 - 11, 12)]
print(f'Generated {len(packed_384)} 384-bit numbers from previous state.')

l0_x = [x for x, y in l0]
l0_y = [y for x, y in l0]

for idx, num in enumerate(packed_384):
    if num in l0_x:
        print(f'Match with l0_x! At offset {idx*12}: {l0_x.index(num)}')
    if num in l0_y:
        print(f'Match with l0_y! At offset {idx*12}: {l0_y.index(num)}')

# What if words are big-endian?
def pack_384_be(words):
    val = 0
    for w in words:
        val = (val << 32) | w
    return val

packed_384_be = [pack_384_be(prev_outputs[i:i+12]) for i in range(0, 624 - 11, 12)]
for idx, num in enumerate(packed_384_be):
    if num in l0_x:
        print(f'Match with l0_x (BE)! At offset {idx*12}: {l0_x.index(num)}')
    if num in l0_y:
        print(f'Match with l0_y (BE)! At offset {idx*12}: {l0_y.index(num)}')
