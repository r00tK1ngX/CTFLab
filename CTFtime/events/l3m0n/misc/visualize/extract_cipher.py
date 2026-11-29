#!/usr/bin/env python3
"""Extract the inner-page number grid into cipher.npy (symbol ids)."""
import re, zlib
import numpy as np

PDF = "src/released/circular_71.pdf"
d = open(PDF, 'rb').read()
streams = {}
for m in re.finditer(rb'(\d+) 0 obj\r?\n(.*?)endobj', d, re.S):
    n = int(m.group(1)); body = m.group(2)
    if b'stream' in body:
        s = body.split(b'stream', 1)[1].lstrip(b'\r\n').rsplit(b'endstream', 1)[0]
        if b'FlateDecode' in body:
            streams[n] = zlib.decompress(s)
rows = []
for n in (14, 16):
    for line in streams[n].decode('latin1').splitlines():
        mm = re.search(r'\((.*)\) Tj', line)
        if mm and re.fullmatch(r'[\d\s]+', mm.group(1)):
            rows.append([int(x) for x in mm.group(1).split()])
flat = [x for r in rows for x in r]
uniq = sorted(set(flat))
m = {v: i for i, v in enumerate(uniq)}
ids = np.array([m[v] for v in flat], dtype=np.int32)
np.save("/home/r00tK1ngX/.hermes/cache/scratch/cipher.npy", ids)
open("/home/r00tK1ngX/.hermes/cache/scratch/cipher_values.txt", "w").write(
    "\n".join(f"{i} {v}" for i, v in enumerate(uniq)))
print("symbols", len(uniq), "tokens", len(ids), "rows", len(rows))
