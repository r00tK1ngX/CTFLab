#!/usr/bin/env python3
"""
Metronome - l3m0nCTF 2026 (Reverse)

Binary 64-bit, stripped, non-PIE. Luong:
  ptrace(PTRACE_TRACEME)                    -> bi debug = "escapement fault"
  doc licence (argv hoac stdin), phai dung 16 ky tu
  init:  rdi = FNV-1a64(tu 0x401236 den 0x401320)   <-- tu bam CODE CUA CHINH NO
         (neu rdtsc delta > 0x2faf080 = 50M cycles thi rdi ^= 0xdeadbeefcafebabe)
         sinh 4 qword "table" tu rdi (LCG/xorshift)
  check: Feistel 4 vong tren 2 qword cua licence, so voi 2 hang so @0x4020a0/0x4020a8
  pass:  hash licence -> xorshift64* keystream -> XOR voi record @0x4020c0 (137 byte)
         -> in ra calibration record chua vendor token (flag)

Vi Feistel kha nghich va table tinh duoc tu chinh file binary, ta **nghich dao**
4 vong de ra licence hop le, khong can patch hay brute force.

Chay: python3 solve.py
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "src", "metronome")
M = 0xFFFFFFFFFFFFFFFF


def off(vaddr):
    """non-PIE: file offset == vaddr - 0x400000 (khop readelf -S)."""
    return vaddr - 0x400000


def fnv1a64(data, h=0xCBF29CE484222325):
    for b in data:
        h = ((h ^ b) * 0x100000001B3) & M
    return h


def build_table(seed):
    """Mo phong 0x40136e: sinh 4 qword (vong lap dung khi rcx == 4*r9)."""
    r11 = 0xA5A5A5A55A5A5A5A
    r10 = 0xD6E8FEB86659FD93
    r9 = 0x6A09E667F3BCC909
    A = 0x243F6A8885A308D3
    B = 0x9E3779B97F4A7C15
    rcx = 0
    tbl = []
    for _ in range(4):
        A = (A * B) & M
        A ^= r11
        A ^= A >> 0x1F
        rdx = (rcx + A) & M
        rdx ^= seed
        rdx = (rdx * r10) & M
        rdx ^= rdx >> 0x20
        tbl.append(rdx)
        rcx = (rcx + r9) & M
    return tbl


def mix(x, t):
    """0x401248: splitmix-style mix cua (x + table[i])."""
    v = (x + t) & M
    v = (v * 0x9E3779B97F4A7C15) & M
    v ^= ((v << 0x1D) | (v >> (64 - 0x1D))) & M
    v = (v * 0xBF58476D1CE4E5B9) & M
    v ^= ((v << 0x20) | (v >> (64 - 0x20))) & M
    return v


def keygen(data, tbl):
    """Nghich dao Feistel 4 vong tu 2 hang so dich -> (lic[0:8], lic[8:16])."""
    t0 = int.from_bytes(data[off(0x4020A0):off(0x4020A0) + 8], "little")
    t1 = int.from_bytes(data[off(0x4020A8):off(0x4020A8) + 8], "little")
    a, b = t0, t1
    for i in (3, 2, 1, 0):                 # vong: (a,b) -> (b, a ^ mix(b+t_i))
        a, b = b ^ mix(a, tbl[i]), a
    return a.to_bytes(8, "little") + b.to_bytes(8, "little")


def hash_licence(lic):
    """0x401428: FNV-ish co rol 29 bit."""
    rax = 0x9E3779B97F4A7C15
    for ch in lic:
        rdx = (ch ^ rax) & M
        rdx = (rdx * 0x100000001B3) & M
        rax = (rdx ^ (rdx >> 0x1D)) & M
    return rax or 1


def xorshift64star(state):
    s = state & M
    s ^= s >> 0x0C
    s ^= (s << 0x19) & M
    s ^= s >> 0x1B
    s &= M
    return s, (s * 0x2545F4914F6CDD1D) & M


def decrypt_record(data, lic):
    """0x4014aa: moi 8 byte dung lai xorshift64*, XOR voi record @0x4020c0."""
    n = int.from_bytes(data[off(0x4020B0):off(0x4020B0) + 8], "little")
    rec = data[off(0x4020C0):off(0x4020C0) + n]
    st = hash_licence(lic)
    out = bytearray()
    r = 0
    for i in range(n):
        if i % 8 == 0:
            st, r = xorshift64star(st)
        out.append(rec[i] ^ ((r >> (8 * (i % 8))) & 0xFF))
    return bytes(out)


def main():
    data = open(BIN, "rb").read()

    seed = fnv1a64(data[off(0x401236):off(0x401320)])     # self-checksum
    print(f"[*] self-hash seed (rdi) = {seed:#018x}")
    tbl = build_table(seed)
    print("[*] table:", " ".join(f"{t:#018x}" for t in tbl))

    lic = keygen(data, tbl)
    print(f"[+] licence = {lic.decode('latin1')!r} ({len(lic)} ky tu)")

    record = decrypt_record(data, lic)
    text = record.decode("latin1")
    print("[+] record (tu mo phong):")
    print(text)

    flag = re.search(r"L3M0[Nn]\{[^}]+\}", text)
    assert flag, "khong thay token trong record"

    # Xac nhan doc lap bang chinh binary
    exe = BIN
    if not os.access(exe, os.X_OK):
        os.chmod(exe, 0o755)
    r = subprocess.run([exe, lic.decode()], capture_output=True, text=True)
    print("[*] binary thuc thi ->", r.stdout.strip().splitlines()[0])
    assert flag.group(0) in r.stdout, "binary khong in token nhu mo phong"
    print(f"[+] FLAG: {flag.group(0)}")
    return flag.group(0)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
