#!/usr/bin/env python3
"""
Abyssal Vault - l3m0nCTF 2026 (Forensics/Stego) -- PROBE HARNESS (chua ra flag)

Muc dich: chay lai toan bo cac ho extraction da thu; khi biet them hint chi can them
model vao la test lai duoc. In ro hit/miss cho tung nhom.

Da loai tru (chi tiet trong notes.md): bit plane don (8 traversal orders), n LSB/pixel,
cyclic plane/depth theo note "2,3,3,4,5,6", band 6x200, row/col cycle, stride/route,
grouping, 255 tap con XOR, share XOR/ADD, derived diff/xor/cmp, base64/base32/hex/DNA,
zlib inflate, PRNG selection, ROR/ROL theo note, XOR/ADD/SUB hang so, columnar transposition.

Chay: /usr/bin/python3 solve.py   (can PIL + numpy)
"""
import base64
import binascii
import os
import re
import sys
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "src", "public", "challenge.png")
NOTE = [2, 3, 3, 4, 5, 6]
TARGETS = (b"L3m0n{", b"L3M0N{")


def pack(bits_, msb=True):
    b = np.asarray(bits_, dtype=np.uint8)
    n = len(b) // 8 * 8
    v = b[:n].reshape(-1, 8)
    if not msb:
        v = v[:, ::-1]
    return ((v * (1 << np.arange(7, -1, -1))).sum(axis=1)).astype(np.uint8).tobytes()


def hit(name, data):
    for t in TARGETS:
        i = data.find(t)
        if i >= 0:
            print(f"  *** HIT {name}: {t!r} @ {i}: {data[i:i+70]!r}")
            return 1
    return 0


def scan(name, bits_, shift=True):
    hits = 0
    offsets = range(8) if shift else (0,)
    for off in offsets:
        for msb in (True, False):
            hits += hit(f"{name} off={off} msb={msb}", pack(np.asarray(bits_)[off:], msb))
    return hits


im = Image.open(PNG).convert("L")
a = np.array(im).astype(np.uint8)
h, w = a.shape
flat = a.reshape(-1)
N = flat.size
bits = [((flat >> k) & 1).astype(np.uint8) for k in range(8)]
print(f"[*] image {w}x{h} grayscale, {N} pixels")

total = 0

print("[1] single bit planes x 4 traversal orders")
orders = {"row": flat, "row_rev": flat[::-1], "col": a.T.reshape(-1)}
snake = a.copy()
snake[1::2] = snake[1::2, ::-1]
orders["snake"] = snake.reshape(-1)
for oname, arr in orders.items():
    bs = [((arr >> k) & 1).astype(np.uint8) for k in range(8)]
    for k in range(8):
        total += scan(f"{oname}_plane{k}", bs[k], shift=False)

print("[2] n LSB per pixel (n=1..6)")
for nb in range(1, 7):
    cols = [bits[j] for j in range(nb - 1, -1, -1)]
    total += scan(f"lsb{nb}_inter", np.stack(cols, axis=1).reshape(-1), shift=False)
    total += scan(f"lsb{nb}_pmajor", np.concatenate(cols), shift=False)

print("[3] cyclic plane & cyclic depth (note pattern)")
for start in range(6):
    idx = np.arange(N)
    pat = np.asarray(NOTE)[(idx + start) % 6]
    sel = np.zeros(N, dtype=np.uint8)
    for k in range(8):
        m = pat == k
        sel[m] = bits[k][m]
    total += scan(f"cycplane_s{start}", sel)
    for within in ("msb", "lsb"):
        out = []
        for i in range(0, min(N, 300000)):
            n = NOTE[(i + start) % 6]
            rng = range(n - 1, -1, -1) if within == "msb" else range(n)
            for j in rng:
                out.append(bits[j][i])
        total += scan(f"cycdepth_s{start}_{within}", np.asarray(out, dtype=np.uint8))

print("[4] XOR of all 255 plane subsets")
for mask in range(1, 256):
    x = np.zeros_like(bits[0])
    for k in range(8):
        if mask >> k & 1:
            x ^= bits[k]
    total += scan(f"xor_mask{mask:08b}", x, shift=False)

print("[5] 6 vertical bands (width 200) -- plane mode")
band = w // 6
out = []
for y in range(h):
    for j in range(6):
        bj = ((a >> NOTE[j]) & 1)          # 2D plane view
        for x in range(j * band, (j + 1) * band):
            out.append(bj[y, x])
total += scan("band_plane", np.asarray(out, dtype=np.uint8), shift=False)

print("[6] base64 / base32 / hex / zlib probes on main streams")
def try_encodings(name, data):
    n = 0
    txt = data.decode("latin1")
    for enc in ("b64", "b32", "hex"):
        for s in (0, 4, 8):
            chunk = txt[s:]
            if enc == "b64":
                chunk = re.match(r"[A-Za-z0-9+/=]*", chunk).group(0)
                fn = lambda c: base64.b64decode(c + "=" * (-len(c) % 4))
            elif enc == "b32":
                chunk = re.match(r"[A-Z2-7=]*", chunk.upper()).group(0)
                chunk = chunk[:len(chunk) // 8 * 8]
                fn = base64.b32decode
            else:
                chunk = re.match(r"[0-9a-fA-F]*", chunk).group(0)
                fn = binascii.unhexlify
            if len(chunk) < 20:
                continue
            try:
                n += hit(f"{name} {enc}@{s}", fn(chunk))
            except Exception:
                pass
    for i in range(len(data) - 2):
        if data[i] == 0x78 and data[i + 1] in (0x01, 0x5E, 0x9C, 0xDA):
            try:
                o = zlib.decompressobj().decompress(data[i:i + 400000])
            except Exception:
                continue
            if len(o) > 32:
                n += hit(f"{name} zlib@{i}", o)
    return n


for k in range(4):
    total += try_encodings(f"plane{k}", pack(bits[k]))

print(f"\n[=] TONG SO HIT: {total}")
print("    (0 = khong co flag trong cac ho da thu; xem notes.md)")
sys.exit(0 if total else 1)
