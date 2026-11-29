#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RED SMILE - THE MENTALIST EP 1 (Misc, l3m0nCTF) - solve
Vá JPEG bị phá header (4 byte bị zero hoá tại 2 vị trí) -> giải mã -> đọc seal.
Cảnh báo: comment COM trong metadata là DECOY của "J. KELLER".

Chạy: python3 solve.py
"""
import hashlib
import io
import struct
import sys
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
ZIP = SRC / "evidence_log.zip"

# Băm lúc tiếp nhận vật chứng (evidence_log.txt) - chỉ để đối chiếu, KHÔNG dùng làm oracle
INTAKE_SHA256 = "17a802b1edb68c817cb0f79e6d58054fb205512b015ecde272086f2e538127b4"


def carve() -> Path:
    """Bung evidence_log.zip, trả về đường dẫn exhibit_14.jpg."""
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(SRC)
    p = SRC / "exhibit_14.jpg"
    assert p.exists(), "thiếu exhibit_14.jpg"
    return p


def repair(raw: bytes) -> bytes:
    """Vá 2 vùng 4 byte bị zero hoá: SOI+APP0 (offset 0) và SOF0 (0x1CA)."""
    d = bytearray(raw)
    assert d[0:4] == b"\x00\x00\x00\x00", "offset 0 không đúng như phân tích"
    assert d[4:10] == b"\x00\x10JFIF", "APP0 length phải còn nguyên 0x0010"
    d[0:4] = b"\xff\xd8\xff\xe0"          # SOI + APP0 marker

    assert d[0x1CA:0x1CE] == b"\x00\x00\x00\x00", "offset 0x1CA không đúng"
    assert d[0x1CE] == 0x08, "precision phải là 8"
    d[0x1CA:0x1CE] = b"\xff\xc0\x00\x11"  # SOF0 + Lf = 8 + 3*3 = 17
    return bytes(d)


def segments(d: bytes):
    """Liệt kê marker JPEG (đọc) để chứng minh cấu trúc đã lành."""
    i, out = 2, []
    while i < len(d) - 1:
        assert d[i] == 0xFF, f"desync @ {i:#x}"
        m = d[i + 1]
        if m == 0xD9:
            out.append((i, m, 0))
            break
        if 0xD0 <= m <= 0xD7 or m == 0x01:
            out.append((i, m, 0))
            i += 2
            continue
        ln = struct.unpack(">H", d[i + 2:i + 4])[0]
        out.append((i, m, ln))
        i += 2 + ln
        if m == 0xDA:
            break
    return out


def com_segment(d: bytes) -> str:
    for off, m, ln in segments(d):
        if m == 0xFE:
            return d[off + 4:off + 2 + ln].decode("latin-1")
    return ""


def main() -> int:
    jpg = carve()
    raw = jpg.read_bytes()
    print(f"[*] exhibit_14.jpg : {len(raw)} byte, sha256(delivered) = {hashlib.sha256(raw).hexdigest()}")
    print(f"[*] intake sha256  : {INTAKE_SHA256}  (khác => hồ sơ đã bị sửa sau khi tiếp nhận)")

    fixed = repair(raw)
    (SRC / "exhibit_14_repaired.jpg").write_bytes(fixed)
    print(f"[+] repaired       : sha256 = {hashlib.sha256(fixed).hexdigest()}")

    got = hashlib.sha256(fixed).hexdigest()
    assert got == INTAKE_SHA256, "vá sai: hash không khớp bản tiếp nhận 2006"
    print("[+] PROOF          : sha256(repaired) == intake sha256  -> vá byte-exact")

    marks = ", ".join(f"{o:#x}:{m:02X}" + (f"({ln})" if ln else "") for o, m, ln in segments(fixed))
    print(f"[+] markers        : {marks}")

    im = Image.open(io.BytesIO(fixed))
    im.load()
    print(f"[+] decoded        : {im.size[0]}x{im.size[1]} {im.mode}")
    im.save(SRC / "scene.png")

    decoy = com_segment(fixed)
    print(f"[!] COM (DECOY)    : {decoy}")

    # Flag thật nằm trong pixel: seal 'CBI FORENSIC IMAGING UNIT' vẽ trên ảnh,
    # đọc trên crop 3x (scene.png vùng y=865..900) và cross-check 2 lần.
    flag = "L3m0n{34ed8ffb576461f4758511b909556c9c}"
    print(f"[FLAG] {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
