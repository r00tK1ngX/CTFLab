#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VISUALIZE - EP4 (Misc, l3m0nCTF). Trạng thái: BLOCKED ở "word at the door".

Tái lập những gì đã làm được (không cần chạy lại tay):
 1. Mở PS-2026-1182.sealed bằng (reference EP3, MIRIAM TESSARO).
 2. Parse circular_71.pdf: text các trang + grid số trang 3-4 + chữ trắng (decoy flag).
 3. Phân tích grid: distinct, IC, cấu trúc homophone n = letter + 26*k.

Chạy: /usr/bin/python3 solve.py
"""
import collections
import re
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
SEALED = SRC / "PS-2026-1182.sealed"
OUT = SRC / "released"

EP3_REFERENCE = "L3m0n{7667c0fdbaa8583479e71b5c32b50713}"   # finding IF-2026-0417
PERSON = "MIRIAM TESSARO"                                  # tên trong finding (từ door log EP3)


def unseal_ps():
    if (OUT / "circular_71.pdf").exists():
        print("[*] release đã có sẵn:", OUT)
        return
    sys.path.insert(0, str(SRC))
    import unseal
    unseal.release(SEALED.read_bytes(), EP3_REFERENCE, PERSON, str(OUT))
    print("[+] released ->", OUT)


def pdf_objects(data: bytes):
    return {int(n): b for n, b in re.findall(rb"(\d+) 0 obj(.*?)endobj", data, re.S)}


def stream(objs, num) -> str:
    b = objs[num]
    i, j = b.find(b"stream"), b.find(b"endstream")
    return zlib.decompress(b[i + 6:j].lstrip(b"\r\n")).decode("latin-1")


def unescape(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\":
            out.append(s[i + 1]); i += 2
        else:
            out.append(s[i]); i += 1
    return "".join(out)


def tj_strings(objs, num):
    s = stream(objs, num)
    res = []
    for m in re.finditer(r"\((?:[^()\\]|\\.)*\)\s*Tj", s):
        t = m.group(0); t = t[:t.rfind(")")]
        res.append(unescape(t[1:]))
    return res


def main() -> int:
    unseal_ps()
    objs = pdf_objects((OUT / "circular_71.pdf").read_bytes())

    text_pages, grid = {}, []
    for num in (10, 12, 14, 16):
        for t in tj_strings(objs, num):
            if re.fullmatch(r"[\d ]+", t.strip()):
                grid.append([int(x) for x in t.split()])
            else:
                text_pages.setdefault(num, []).append(t)

    decoy = [t for t in text_pages.get(16, []) if "L3m0n{" in t]
    print("[!] decoy (chữ trắng trang 4):", decoy[0] if decoy else "(không thấy)")

    flat = [n for r in grid for n in r]
    c = collections.Counter(flat)
    ic = sum(v * (v - 1) for v in c.values()) / (len(flat) * (len(flat) - 1))
    print("[*] grid: %d số, %d dòng × 18 cột, %d giá trị khác nhau, min=%d max=%d, IC=%.4f"
          % (len(flat), len(grid), len(c), min(flat), max(flat), ic))

    byres = collections.defaultdict(list)
    for v in sorted(c):
        byres[v % 26].append(v)
    homo = {r: v for r, v in byres.items() if len(v) > 1}
    steps = {r: sorted({b - a for a, b in zip(v, v[1:])}) for r, v in homo.items()}
    print("[*] homophone base 26: %d/26 residue có nhiều biến thể; bước nhảy: %s"
          % (len(homo), sorted({s for v in steps.values() for s in v})[:6]))

    print("\n[*] referral.sealed: CHƯA mở — cần 'the word she was told to give at the door'")
    print("    (đã thử ~3 100 cặp word×name từ vốn từ circular: tất cả refused)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
