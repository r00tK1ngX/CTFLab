#!/usr/bin/env python3
"""Visual hypotheses for the numeric block: polyline, scatter, per-line sparklines."""
import re, zlib, os
from PIL import Image, ImageDraw

PDF = "src/released/circular_71.pdf"
OUT = "viz/"
os.makedirs(OUT, exist_ok=True)

data = open(PDF, 'rb').read()
streams = {}
for m in re.finditer(rb'(\d+) 0 obj\r?\n(.*?)endobj', data, re.S):
    num = int(m.group(1)); body = m.group(2)
    if b'stream' in body:
        s = body.split(b'stream', 1)[1].lstrip(b'\r\n').rsplit(b'endstream', 1)[0]
        if b'FlateDecode' in body:
            streams[num] = zlib.decompress(s)

rows = []
for num in (14, 16):
    for line in streams[num].decode('latin1').splitlines():
        mm = re.search(r'\((.*)\) Tj', line)
        if mm and re.fullmatch(r'[\d\s]+', mm.group(1)):
            rows.append([int(x) for x in mm.group(1).split()])
flat = [x for r in rows for x in r]

# 1. polyline value vs index
W, H = 1499, 120
img = Image.new("L", (W, H), 255); d = ImageDraw.Draw(img)
pts = [(i, H - 1 - int((v - 12) / (98 - 12) * (H - 1))) for i, v in enumerate(flat)]
d.line(pts, fill=0)
img.resize((W * 1, H * 4), Image.NEAREST).save(OUT + "polyline.png")

# 2. scatter of pairs
S = 700
img = Image.new("L", (S, S), 255); d = ImageDraw.Draw(img)
for i in range(0, len(flat) - 1, 2):
    x = int(flat[i] / 100 * (S - 1)); y = S - 1 - int(flat[i + 1] / 100 * (S - 1))
    d.point((x, y), fill=0)
img.save(OUT + "scatter_pairs.png")

# 3. sparklines: each line of 18 values -> small plot
cw, ch, pad = 60, 40, 10
cols = 4
n = len(rows)
rowsn = (n + cols - 1) // cols
img = Image.new("L", (cols * (cw + pad) + pad, rowsn * (ch + pad) + pad), 255)
d = ImageDraw.Draw(img)
for i, r in enumerate(rows):
    ox = pad + (i % cols) * (cw + pad); oy = pad + (i // cols) * (ch + pad)
    p = [(ox + j * cw / (len(r) - 1 if len(r) > 1 else 1),
          oy + ch - (v - 10) / 90 * ch) for j, v in enumerate(r)]
    d.line(p, fill=0)
img.save(OUT + "sparklines.png")

# 4. digits as image (all digits 1-9 as gray)
dig = [[int(c) for v in r for c in str(v)] for r in rows]
mw = max(len(x) for x in dig)
img = Image.new("L", (mw, n), 255); d = ImageDraw.Draw(img)
for i, dd in enumerate(dig):
    for j, c in enumerate(dd):
        d.point((j, i), fill=255 - c * 28)
img.resize((mw * 8, n * 8), Image.NEAREST).save(OUT + "digits.png")
print("ok")
