#!/usr/bin/env python3
"""Tham do bang con tro JIT dang song tren host. Chay TREN HOST trong ~/"""
import os, sys, time, subprocess

BIN = os.path.expanduser("~/ad7e550b")
N = 33
PERM_V = 0x4020
TABLE_V = 0x4120


def bias_of(pid):
    lines = open(f"/proc/{pid}/maps").read().splitlines()
    for ln in lines:
        if "ad7e550b" in ln:
            p = ln.split()
            if int(p[2], 16) == 0x1000:
                return int(p[0].split("-")[0], 16) - 0x1000
    for ln in lines:
        if "ad7e550b" in ln:
            return int(ln.split()[0].split("-")[0], 16)
    return None


p = subprocess.Popen([BIN, "A" * N], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
pid = p.pid
time.sleep(0.4)
b = bias_of(pid)
print("pid", pid, "bias", hex(b) if b is not None else None, flush=True)
if b is None:
    sys.exit("no bias")

try:
    fd = os.open(f"/proc/{pid}/mem", os.O_RDONLY)
except Exception as e:
    sys.exit(f"open /proc/{pid}/mem FAIL: {e}")

perm = [int.from_bytes(os.pread(fd, 4, b + PERM_V + 4 * i), "little") for i in range(N)]
print("perm =", perm, flush=True)
print("perm la hoan vi 0..32:", sorted(perm) == list(range(N)), flush=True)

t0 = time.time()
seen = {}
while time.time() - t0 < 40:
    try:
        raw = os.pread(fd, 8 * N, b + TABLE_V)
    except Exception as e:
        print(f"[{time.time()-t0:6.2f}s] pread FAIL {e}", flush=True)
        break
    if len(raw) < 8 * N:
        break
    vals = [int.from_bytes(raw[8 * i:8 * i + 8], "little") for i in range(N)]
    key = tuple(vals)
    if key not in seen:
        seen[key] = round(time.time() - t0, 2)
        nz = sum(1 for v in vals if v)
        print(f"[{time.time()-t0:6.2f}s] snapshot#{len(seen)} nonzero={nz} "
              f"first8={[hex(v) for v in vals[:8]]}", flush=True)
    if p.poll() is not None:
        print("process exited at", round(time.time() - t0, 2), flush=True)
        break
    time.sleep(0.05)

print(f"\ntong so snapshot khac nhau: {len(seen)}", flush=True)
try:
    print("STDOUT:", repr(p.stdout.read().decode(errors="replace")[:300]), flush=True)
except Exception:
    pass
print("rc:", p.wait(), flush=True)
