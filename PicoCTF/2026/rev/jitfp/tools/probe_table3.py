#!/usr/bin/env python3
"""probe v3: dump TOAN BO 33 con tro moi khi bang thay doi, kem timestamp."""
import os, sys, time, subprocess

BIN = os.path.expanduser("~/ad7e550b")
N = 33
PERM_V = 0x4020
TABLE_V = 0x4120


def bias_of(pid):
    for ln in open(f"/proc/{pid}/maps"):
        if "ad7e550b" in ln:
            p = ln.split()
            if int(p[2], 16) == 0x1000:
                return int(p[0].split("-")[0], 16) - 0x1000
    return None


def read_table(fd, b):
    raw = os.pread(fd, 8 * N, b + TABLE_V)
    return tuple(int.from_bytes(raw[8 * i:8 * i + 8], "little") - b for i in range(N))


p = subprocess.Popen([BIN, "A" * N], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
pid = p.pid
time.sleep(0.3)
b = bias_of(pid)
fd = os.open(f"/proc/{pid}/mem", os.O_RDONLY)
perm = [int.from_bytes(os.pread(fd, 4, b + PERM_V + 4 * i), "little") for i in range(N)]
print("PERM " + " ".join(f"{v:x}" for v in perm), flush=True)
print(f"BIAS {b:x}", flush=True)

t0 = time.time()
prev = None
n = 0
while time.time() - t0 < 36:
    try:
        cur = read_table(fd, b)
    except Exception as e:
        print("ERR", e, flush=True)
        break
    if cur != prev:
        n += 1
        print(f"S {time.time()-t0:.3f} " + " ".join(f"{v:x}" for v in cur), flush=True)
        prev = cur
    if p.poll() is not None:
        print(f"EXIT {time.time()-t0:.3f}", flush=True)
        break
    time.sleep(0.02)
print(f"SNAPSHOTS {n}", flush=True)
p.wait()
