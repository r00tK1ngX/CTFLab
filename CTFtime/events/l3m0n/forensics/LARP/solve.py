#!/usr/bin/env python3
"""
LARP (L3m0nCTF 2026, Forensics) — extraction + decryption pipeline.

Trạng thái: 6/8 shard đã trích xuất và verify. S3 (4.gif) và S7 (8.gif) chưa tìm ra.
Script này:
  1. Trích xuất 6 shard đã biết (đúng quy ước marker=1, MSB-first).
  2. Dựng key AES-256 theo order clock (S4,S2,S6,S8,S1,S5,S7,S3).
  3. Decrypt payload G1LD v2.0 trong 1.jpeg và in plaintext.
Chạy:  python3 solve.py [S3_hex] [S7_hex]
       (mặc định dùng decoy ffffffff / 44444444)
"""
import sys, zlib, struct
import numpy as np
from PIL import Image
from Crypto.Cipher import AES

SRC = '/home/r00tK1ngX/CTFLab/CTFtime/events/l3m0n/forensics/LARP/src/'

# ---------------------------------------------------------------- GIF parsing
def blocks(d, i):
    out = bytearray()
    while True:
        n = d[i]; i += 1
        if n == 0:
            return bytes(out), i
        out += d[i:i+n]; i += n

def lzw_decode(raw, mcs):
    clear = 1 << mcs; eoi = clear + 1
    dic = {i: bytes([i]) for i in range(clear)}
    cs = mcs + 1; nxt = clear + 2; bp = 0; prev = None; out = bytearray()
    def rc(bp, cs):
        v = 0
        for k in range(cs):
            bi = (bp + k) >> 3
            if bi >= len(raw):
                return None
            v |= ((raw[bi] >> ((bp + k) & 7)) & 1) << k
        return v
    while True:
        c = rc(bp, cs)
        if c is None: break
        bp += cs
        if c == clear:
            dic = {i: bytes([i]) for i in range(clear)}; nxt = clear + 2; cs = mcs + 1; prev = None; continue
        if c == eoi: break
        if prev is None: entry = dic[c]
        elif c in dic: entry = dic[c]
        elif c == nxt: entry = prev + prev[:1]
        else: break
        out += entry
        if prev is not None:
            dic[nxt] = prev + entry[:1]; nxt += 1
            if nxt == (1 << cs) and cs < 12: cs += 1
        prev = entry
    return bytes(out)

def gif_stream(name):
    d = open(SRC + name, 'rb').read()
    i = 6
    w, h, fl, bg, ar = struct.unpack('<HHBBB', d[i:i+7]); i += 7
    if fl & 0x80: i += 3 * (2 ** (1 + (fl & 7)))
    while i < len(d):
        t = d[i]
        if t == 0x3B: return None
        if t == 0x21:
            i += 2; _, i = blocks(d, i); continue
        if t == 0x2C:
            i += 1
            x, y, iw, ih, f = struct.unpack('<HHHHB', d[i:i+9]); i += 9
            if f & 0x80: i += 3 * (2 ** (1 + (f & 7)))
            mcs = d[i]; i += 1
            raw, i = blocks(d, i)
            return w, h, iw, ih, bool(f & 0x40), mcs, raw
    return None

# ---------------------------------------------------------------- shard decode
def grid_bits(idx, spans, y0, bh, markset):
    """4 block x 8 span -> 32 bits, MSB = span trai nhat."""
    H, W = idx.shape
    edges = [round(s * W / spans) for s in range(spans + 1)]
    bits = []
    for b in range(4):
        for s in range(spans):
            cell = idx[y0 + b*bh:y0 + (b+1)*bh, edges[s]:edges[s+1]]
            on = np.isin(cell, list(markset)).mean() > 0.5
            bits.append(1 if on else 0)
    return bytes(int(''.join(map(str, bits[k:k+8])), 2) for k in range(0, 32, 8))

def extract_shards():
    out = {}
    # S1: 2.gif — image cao hon canvas, strip 4 block x 15 hang, marker [25,25,25]
    W, H, IW, IH, interl, mcs, raw = gif_stream('2.gif')
    px = lzw_decode(raw, mcs)
    idx = np.frombuffer(px, dtype=np.uint8).reshape(IH, IW)   # interlace reconstruction needed
    im = Image.open(SRC + '2.gif').convert('P')
    a = np.array(im).astype(int)
    out['S1'] = grid_bits(a, 8, 431, 15, {175})          # marker [25,25,25]
    # S2: 3.gif — 4 sub-block 1 byte trong comment thu 2
    d = open(SRC + '3.gif', 'rb').read()
    i = d.find(b'\x21\xfe', 800)
    j = i + 2; vals = bytearray()
    while True:
        n = d[j]; j += 1
        if n == 0: break
        vals += d[j:j+n]; j += n
    out['S2'] = bytes(vals[-4:])
    # S4: 5.gif — Plain Text Extension sub-block
    d = open(SRC + '5.gif', 'rb').read()
    j = d.find(b'\x21\x01')
    out['S4'] = d[j+2+1+12+1: j+2+1+12+1+4]
    # S5: 6.gif — 20 byte sau trailer, zlib @ off 8
    d = open(SRC + '6.gif', 'rb').read()
    out['S5'] = zlib.decompress(d[-20:][8:])
    # S6: 7.gif — transparent index 220, grid 4x10 o hang 217
    im = Image.open(SRC + '7.gif').convert('P')
    a = np.array(im).astype(int)
    out['S6'] = grid_bits(a, 8, 217, 10, {220})
    # S8: 9.gif — 40 frame, frame >=8, bit1 cua (d-2000)/10
    im = Image.open(SRC + '9.gif')
    ds = []
    for fr in range(im.n_frames):
        im.seek(fr); ds.append(im.info.get('duration'))
    bits = [((d - 2000) // 10) >> 1 for d in ds[8:40]]
    out['S8'] = bytes(int(''.join(map(str, bits[k:k+8])), 2) for k in range(0, 32, 8))
    return out

# ---------------------------------------------------------------- payload
def load_payload():
    d = open(SRC + '1.jpeg', 'rb').read()
    tail = d[d.rfind(b'\xff\xd9') + 2:]
    assert tail[:5] == b'\x8fG1LD'
    return tail[7:23], tail[23:]

def main():
    s3 = bytes.fromhex(sys.argv[1]) if len(sys.argv) > 1 else bytes.fromhex('ffffffff')
    s7 = bytes.fromhex(sys.argv[2]) if len(sys.argv) > 2 else bytes.fromhex('44444444')
    sh = extract_shards()
    sh['S3'] = s3; sh['S7'] = s7
    order = ['S4', 'S2', 'S6', 'S8', 'S1', 'S5', 'S7', 'S3']
    key = b''.join(sh[k] for k in order)
    print('shards:', {k: v.hex() for k, v in sh.items()})
    print('key   :', key.hex())
    iv, ct = load_payload()
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
    ratio = sum(1 for c in pt if 32 <= c < 127 or c in (9, 10, 13)) / len(pt)
    print('printable ratio: %.3f' % ratio)
    print(repr(pt[:200]))

if __name__ == '__main__':
    main()
