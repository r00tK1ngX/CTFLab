#!/usr/bin/env python3
"""
Private Property - L3m0nCTF 2026 (Reverse)
Full end-to-end solver from src/private_property.png -> flag.
"""
import hashlib
import io
import os
import struct
import zipfile
import zlib

from Crypto.Cipher import AES
from sympy import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_PATH = os.path.join(HERE, "src", "private_property.png")

# secp256k1 parameters
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N_ORD = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8


def pt_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1) * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow((x2 - x1) % P, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(k, pt=(Gx, Gy)):
    res = None
    cur = pt
    while k:
        if k & 1:
            res = pt_add(res, cur)
        cur = pt_add(cur, cur)
        k >>= 1
    return res


def unfilter_png_scanlines(raw: bytes, width: int, height: int, bpp: int = 3) -> bytes:
    stride = width * bpp
    out = bytearray()
    prev = bytearray(stride)
    i = 0
    for _ in range(height):
        f = raw[i]
        line = bytearray(raw[i + 1 : i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 0xFF
            elif f == 2:
                line[x] = (line[x] + b) & 0xFF
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 0xFF
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
        out += line
        prev = line
    return bytes(out)


def extract_vault_from_png(png_path: str) -> bytes:
    data = open(png_path, "rb").read()
    pos = 8
    chunks = []
    while pos < len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        ctype = data[pos + 4 : pos + 8]
        cdata = data[pos + 8 : pos + 8 + length]
        chunks.append((ctype, cdata))
        pos += 12 + length

    ihdr = next(c for t, c in chunks if t == b"IHDR")
    w, h = struct.unpack(">II", ihdr[:8])
    idat = b"".join(c for t, c in chunks if t == b"IDAT")
    pixels = unfilter_png_scanlines(zlib.decompress(idat), w, h, bpp=3)
    key = hashlib.sha256(ihdr + pixels).digest()

    ppxa = [c for t, c in chunks if t == b"pPxA"]
    # Filter out decoy chunks (whose first XORed byte is >= len(ppxa)) and sort by chunk index
    real = sorted(
        [c for c in ppxa if (c[0] ^ key[0]) < len(ppxa)],
        key=lambda c: c[0] ^ key[0],
    )
    stream = b"".join(c[1:] for c in real)
    plain_zlib = bytes(b ^ key[j % 32] for j, b in enumerate(stream))
    apk_bytes = zlib.decompressobj().decompress(plain_zlib)

    with zipfile.ZipFile(io.BytesIO(apk_bytes)) as zf:
        return zf.read("assets/vault.bin")


def recover_private_key_hnp(vault: bytes, m: int = 8) -> int:
    n_rec = struct.unpack(">H", vault[9:11])[0]
    recs = [vault[16 + i * 97 : 16 + (i + 1) * 97] for i in range(n_rec)]
    qx = int.from_bytes(vault[6418:6450], "big")
    qy = int.from_bytes(vault[6450:6482], "big")

    # Nonce k_i has 5 zero bytes [0..4], 5 LCG bytes [5..9], 22 zero bytes [10..31]
    # => k_i = u_i * 2^176 with 0 <= u_i < 2^40
    inv2_176 = pow(1 << 176, N_ORD - 2, N_ORD)
    a_list, b_list = [], []
    for rec in recs:
        if rec[0] != 1:
            continue
        z = int.from_bytes(rec[1:33], "big")
        r = int.from_bytes(rec[33:65], "big")
        s = int.from_bytes(rec[65:97], "big")
        invs = pow(s, N_ORD - 2, N_ORD)
        a_list.append((z * invs * inv2_176) % N_ORD)
        b_list.append((r * invs * inv2_176) % N_ORD)
        if len(a_list) == m:
            break

    dim = m + 2
    mat = [[0] * dim for _ in range(dim)]
    for i in range(m):
        mat[i][i] = N_ORD << 216
        mat[m][i] = b_list[i] << 216
        mat[m + 1][i] = a_list[i] << 216
    mat[m][m] = 1
    mat[m + 1][m + 1] = 1 << 256

    reduced = Matrix(mat).lll()
    for row in range(dim):
        vec = [int(reduced[row, col]) for col in range(dim)]
        if abs(vec[-1]) == (1 << 256):
            sign = 1 if vec[-1] > 0 else -1
            d_cand = (sign * vec[m]) % N_ORD
            if pt_mul(d_cand) == (qx, qy):
                return d_cand
    raise RuntimeError("Failed to recover private key via LLL")


def decrypt_vault(vault: bytes, priv_d: int) -> str:
    n_rec = struct.unpack(">H", vault[9:11])[0]
    priv_bytes = priv_d.to_bytes(32, "big")
    aes_key = hashlib.sha256(priv_bytes).digest()

    iv_off = 0x50 + n_rec * 0x61
    iv = vault[iv_off : iv_off + 16]
    clen = struct.unpack(">I", vault[iv_off + 16 : iv_off + 20])[0]
    ct = vault[iv_off + 20 : iv_off + 20 + clen]

    pt = AES.new(aes_key, AES.MODE_CBC, iv=iv).decrypt(ct)
    pad = pt[-1]
    assert 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad
    pt = pt[:-pad]
    assert pt.startswith(b"PP-STAGE2\x00")

    stage2_key = hashlib.sha256(aes_key + b"PrivateProperty stage two").digest()
    return bytes(b ^ stage2_key[j % 32] for j, b in enumerate(pt[10:])).decode("utf-8")


def solve():
    vault = extract_vault_from_png(PNG_PATH)
    priv_d = recover_private_key_hnp(vault)
    flag = decrypt_vault(vault, priv_d)
    print(f"[+] Recovered private key: {priv_d:064x}")
    print(f"[+] Flag: {flag}")


if __name__ == "__main__":
    solve()
