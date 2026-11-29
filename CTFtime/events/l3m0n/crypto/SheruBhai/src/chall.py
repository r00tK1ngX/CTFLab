import os, random
from Crypto.Util.number import bytes_to_long
from Crypto.Util.Padding import pad
from secret import msg1, msg2, flag

P = 2**384 - 2**128 - 2**96 + 2**32 - 1
A = -3
B = 0xb3312fa7e23ee7e4988e056be3f82d19181d9c6efe8141120314088f5013875ac656398d8a2ed19d2a85c8edd3ec2aef
Q = 0xffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52973
G = (0xaa87ca22be8b05378eb1c71ef320ad746e1d3b628ba79b9859f741e082542a385502f25dbf55296c3a545e3872760ab7,
     0x3617de4a96262c6f5d9e98bf9292dc29f8f41dbd289a147ce9da3113b5f0b8c00a60b1ce1d7e819d7a431d7c90ea0e5f)

def _dbl(X, Y, Z):
    if Z == 0 or Y == 0: return (1, 1, 0)
    S = 4 * X * Y * Y % P
    M = (3 * X * X + A * pow(Z, 4, P)) % P
    X2 = (M * M - 2 * S) % P
    return X2, (M * (S - X2) - 8 * pow(Y, 4, P)) % P, 2 * Y * Z % P

def _add(p1, p2):
    X1, Y1, Z1 = p1; X2, Y2, Z2 = p2
    if Z1 == 0: return p2
    if Z2 == 0: return p1
    U1, U2 = X1 * Z2 * Z2 % P, X2 * Z1 * Z1 % P
    S1, S2 = Y1 * pow(Z2, 3, P) % P, Y2 * pow(Z1, 3, P) % P
    if U1 == U2:
        return _dbl(X1, Y1, Z1) if S1 == S2 else (1, 1, 0)
    H, R = (U2 - U1) % P, (S2 - S1) % P
    H2 = H * H % P; H3 = H * H2 % P
    X3 = (R * R - H3 - 2 * U1 * H2) % P
    return X3, (R * (U1 * H2 - X3) - S1 * H3) % P, H * Z1 * Z2 % P

def x_of_multiple(k):
    R, T = (1, 1, 0), (G[0], G[1], 1)
    while k:
        if k & 1: R = _add(R, T)
        T = _dbl(*T); k >>= 1
    X, _, Z = R
    return X * pow(Z * Z, -1, P) % P

flag = pad(flag, 96)
d1, d2 = bytes_to_long(flag[:48]), bytes_to_long(flag[48:])
assert all(0x20 <= c <= 0x7f for c in msg1) and len(msg1) == 4
assert all(0x20 <= c <= 0x7f for c in msg2) and len(msg2) == 48
z1, z2 = bytes_to_long(msg1), bytes_to_long(msg2)

def sign(z, d, k):
    r = x_of_multiple(k) % Q
    return r, (z + r * d) * pow(k, -1, Q) % Q

def sign_prequel(n=14):
    sigs = []
    for _ in range(n):
        hi = random.getrandbits(192)
        lo = random.getrandbits(160)
        sigs.append(sign(z1, d1, (hi << 192) | (z1 << 160) | lo))
    floats = [random.random() for _ in range(550)]
    return sigs, floats

def sign_original():
    for _ in range(int.from_bytes(os.urandom(3), 'big') & ((1 << 18) - 1)):
        random.getrandbits(32)
    return [sign(z2, d2, random.getrandbits(384)) for _ in range(5)]

if __name__ == "__main__":
    sigs, floats = sign_prequel()
    print(sigs)
    print(floats)
    print(sign_original())
