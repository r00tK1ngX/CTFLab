#!/usr/bin/env python3
"""
The Oracle's Lattice v2.0 - l3m0nCTF 2026 (Crypto)

LWE:  b_i = sum_j A[i][j] * s_j + e_i  (mod q=65537),  n=256, m=265 samples.
Noise e_i = XorShift32(seed).randint(-100,100) voi seed = os.urandom(4) & 0x3FFFFFFF
(30 bit).  Secret s = flag (bytes) padded bang '_'.

Y tuong:
 1. 265 > 256 => ton tai 9 vector y (mod q) sao cho y^T A = 0.  Voi e dung:
        y^T (b - e) = 0 (mod q).
    Khong can biet s, khong can lattice reduction 256 chieu -> test seed cuc re
    (258 phep nhan + 258 buoc XorShift).
 2. Brute force 2^30 seed bang C + OpenMP (~3 phut / 8 thread), loc bang 2 quan he
    (xac suat false positive ~ 1/q^2).
 3. Voi seed dung: e biet -> t = b - e mod q -> giai tuyen tinh A s = t mod q
    -> secret -> flag.

Chay: python3 solve.py    (can gcc; ~3-5 phut)
"""
import json
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "output.txt")
Q = 65537
M_FILTER = 258          # so sample dung cho bo loc (>= n+2)
N_REL = 2               # so quan he null-space dung de loc


def parse_samples(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    A, b = [], []
    for a_str, b_str in re.findall(r"a = (\[[^\]]+\])\s*\r?\nb = (\d+)", txt):
        A.append(json.loads(a_str))
        b.append(int(b_str))
    return A, b


def null_space_basis(A, q):
    """y in Z_q^m sao cho A^T y = 0  (m = so sample)."""
    m, n = len(A), len(A[0])
    M = [[A[i][j] for i in range(m)] for j in range(n)]     # A^T (n x m)
    piv_cols = []
    row = 0
    for col in range(m):
        piv = next((r for r in range(row, n) if M[r][col] % q), None)
        if piv is None:
            continue
        M[row], M[piv] = M[piv], M[row]
        inv = pow(M[row][col], -1, q)
        M[row] = [(x * inv) % q for x in M[row]]
        for r in range(n):
            if r != row and M[r][col]:
                f = M[r][col]
                Mr, Mrow = M[r], M[row]
                M[r] = [(x - f * y) % q for x, y in zip(Mr, Mrow)]
        piv_cols.append(col)
        row += 1
        if row == n:
            break
    free = [c for c in range(m) if c not in set(piv_cols)]
    basis = []
    for fc in free:
        v = [0] * m
        v[fc] = 1
        for r, pc in enumerate(piv_cols):
            v[pc] = (-M[r][fc]) % q
        basis.append(v)
    return basis


def xorshift32_seq(seed, count):
    st = seed & 0xFFFFFFFF
    if st == 0:
        st = 1
    out = []
    for _ in range(count):
        st ^= (st << 13) & 0xFFFFFFFF
        st ^= (st >> 17) & 0xFFFFFFFF
        st ^= (st << 5) & 0xFFFFFFFF
        out.append(st % 201 - 100)
    return out


def solve_mod_q(A, t, q, n):
    """Giai A s = t (mod q) bang Gauss-Jordan tren n hang dau."""
    M = [[A[i][j] for j in range(n)] + [t[i]] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] % q), None)
        if piv is None:
            raise ValueError(f"ma tran suy bien tai cot {col}")
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, q)
        M[col] = [(x * inv) % q for x in M[col]]
        for r in range(n):
            if r != col and M[r][col]:
                f = M[r][col]
                Mr, Mc = M[r], M[col]
                M[r] = [(x - f * y) % q for x, y in zip(Mr, Mc)]
    return [M[i][n] % q for i in range(n)]


def build_scanner():
    exe = os.path.join(HERE, "seedscan")
    src = os.path.join(HERE, "seedscan.c")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-o", exe, src], check=True)
    return exe


def main():
    A, b = parse_samples(SRC)
    m, n = len(A), len(A[0])
    print(f"[*] {m} samples, n={n}, q={Q}")

    basis = null_space_basis(A, Q)
    print(f"[*] null space dim = {len(basis)}  (m - n = {m - n})")
    rel = basis[:N_REL]

    # kiem tra quan he: y^T A == 0
    for y in rel:
        assert all(sum(y[i] * A[i][j] for i in range(m)) % Q == 0 for j in (0, n // 2, n - 1))

    # file loc cho C
    filt = os.path.join(HERE, "filter.bin")
    with open(filt, "wb") as f:
        f.write(struct.pack("<III", Q, M_FILTER, N_REL))
        f.write(struct.pack(f"<{M_FILTER}I", *b[:M_FILTER]))
        for y in rel:
            f.write(struct.pack(f"<{M_FILTER}I", *[v % Q for v in y[:M_FILTER]]))

    exe = build_scanner()
    print("[*] brute force 2^30 seed (C/OpenMP) ...")
    r = subprocess.run([exe, filt, str(1 << 30)], capture_output=True, text=True)
    seeds = [int(x) for x in re.findall(r"HIT seed=(\d+)", r.stdout)]
    print(f"[*] ung vien seed: {seeds}")
    if r.stderr.strip():
        print("    " + r.stderr.strip().splitlines()[-1])

    for seed in seeds:
        e = xorshift32_seq(seed, m)
        t = [(b[i] - e[i]) % Q for i in range(m)]
        s = solve_mod_q(A, t, Q, n)
        if any(not (0 <= x < 256) for x in s):
            continue
        secret = bytes(s)
        # kiem tra toan bo sample
        if any((sum(A[i][j] * s[j] for j in range(n)) + e[i]) % Q != b[i] for i in range(m)):
            print(f"[-] seed {seed}: khong khop tat ca sample, bo qua")
            continue
        text = secret.decode("latin1")
        print(f"[+] seed = {seed} ({seed:#x})")
        print(f"[+] secret = {text!r}")
        flag = text[:text.index('}') + 1]
        print(f"[+] FLAG: {flag}")
        return flag

    print("[-] that bai")
    return None


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
