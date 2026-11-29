#!/usr/bin/env python3
"""
JITFP - phan HOST: doc bang con tro JIT dang song qua /proc/<pid>/mem,
dump lai 1 dong / 1 lan bang doi.

Chay TREN HOST (khong ghi duoc file, nen bom qua stdin):
    ssh ... 'cd ~ && python3 -' < tools/solve_on_host.py > artifacts/dump.txt

Vi sao doc duoc: binary tu goi prctl(PR_SET_PTRACER, -1) luc khoi dong
-> PR_SET_PTRACER_ANY, nen tien trinh khac doc /proc/<pid>/mem duoc.
Khong can gdb (host khong co gdb, va / cung read-only).
"""
import os, subprocess, sys, time

BIN = os.path.expanduser("~/ad7e550b")
N = 33
PERM_V = 0x4020      # .data: u32[33] permutation (tinh)
TABLE_V = 0x4120     # .bss : void*[33] bang JIT (service va luc runtime)
RUN_SECONDS = 36


def bias_of(pid):
    for ln in open(f"/proc/{pid}/maps"):
        if "ad7e550b" in ln:
            p = ln.split()
            if int(p[2], 16) == 0x1000:
                return int(p[0].split("-")[0], 16) - 0x1000
    return None


def main():
    p = subprocess.Popen([BIN, "A" * N],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pid = p.pid
    time.sleep(0.3)
    b = bias_of(pid)
    if b is None:
        sys.exit("ERR: khong tim thay mapping cua binary")
    fd = os.open(f"/proc/{pid}/mem", os.O_RDONLY)
    perm = [int.from_bytes(os.pread(fd, 4, b + PERM_V + 4 * i), "little") for i in range(N)]
    print("PERM " + " ".join(f"{v:x}" for v in perm), flush=True)

    t0 = time.time()
    prev, n = None, 0
    while time.time() - t0 < RUN_SECONDS:
        raw = os.pread(fd, 8 * N, b + TABLE_V)
        cur = tuple(int.from_bytes(raw[8 * i:8 * i + 8], "little") - b for i in range(N))
        if cur != prev:
            n += 1
            print(f"S {time.time()-t0:.3f} " + " ".join(f"{v:x}" for v in cur), flush=True)
            prev = cur
        if p.poll() is not None:
            break
        time.sleep(0.02)
    print(f"SNAPSHOTS {n}", flush=True)


main()
