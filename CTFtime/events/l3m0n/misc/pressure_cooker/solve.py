#!/usr/bin/env python3
"""
PRESSURE COOKER - l3m0nCTF 2026 (Misc)

pressure-cooker.zip
└── pressure-cooker/pressure.zip        (zip comment: "X-Pressure-Chain: active")
    └── ... 25 entry (telemetry/log/cache decoy) + DUNG 1 nested .zip moi tang
        tang sau nho hon tang truoc ~10 KB (1.05 MB -> 11.8 KB)
        => chuoi 100 tang (stage_001 .. stage_100 - note file note noi "partition 100")
        tang cuoi (depth 99) khong con nested zip, co them entry `final/flag.txt`.

Bai hoc: KHONG giai nen toan bo (100 x ~25 file, va co the la zip bomb neu lam sai).
Cach an toan: mo zip TRONG BO NHO (zipfile + BytesIO), chi doc entry nho, chi recurse
vao entry .zip duy nhat, gioi han depth + phat hien cycle bang sha256, va quet
signature flag trong moi entry.

Chay: python3 solve.py
"""
import hashlib
import io
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "pressure-cooker.zip")
OUTER_ENTRY = "pressure-cooker/pressure.zip"          # lop boc ngoai cung
MAX_DEPTH = 400
FLAG_RE = re.compile(rb"L3[Mm]0[Nn]\{[^}\r\n]*\}")


def open_zip(data, label):
    try:
        return zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        return None


def walk(data, label, depth=0, seen=None):
    """Tra ve (flag, chain, last_zip) - duyet theo chieu sau, khong ghi ra dia."""
    if seen is None:
        seen = set()
    h = hashlib.sha256(data).hexdigest()
    if h in seen:
        print(f"[!] CYCLE detected at depth {depth} ({label})")
        return None, seen, None
    seen.add(h)
    if depth > MAX_DEPTH:
        print(f"[!] depth limit {MAX_DEPTH}")
        return None, seen, None

    z = open_zip(data, label)
    if z is None:
        return None, seen, None

    names = z.namelist()
    nested = [n for n in names if n.endswith((".zip", ".jar", ".docx", ".apk"))]
    flag = None

    for n in names:
        if n in nested:
            continue
        info = z.getinfo(n)
        if info.file_size > 8_000_000:                  # chan file phi ly
            continue
        try:
            blob = z.read(n)
        except Exception as exc:                        # zip bomb / corrupt
            print(f"    [skip] {n}: {exc}")
            continue
        m = FLAG_RE.search(blob)
        if m and flag is None:
            flag = m.group(0).decode()
            print(f"[+] FLAG at depth {depth} entry {n}: {flag}")

    print(f"[depth {depth:3d}] {label}: {len(names)} entries, "
          f"{len(data):,} B, comment={z.comment!r}, nested={nested or '-'}")

    if not nested:
        print(f"    -> FINAL LEVEL. Files: {sorted(names)}")
        return flag, seen, z

    # follow the single nested archive (chain), still scanning its siblings above
    child = z.read(nested[0])
    f2, seen2, last = walk(child, nested[0], depth + 1, seen)
    return flag or f2, seen2, last


def main():
    outer = open_zip(open(SRC, "rb").read(), SRC)
    assert outer is not None, "khong mo duoc zip ngoai"
    # lop ngoai: pressure-cooker/{pressure.zip, chall.md}
    inner = outer.read(OUTER_ENTRY)
    flag, seen, last = walk(inner, OUTER_ENTRY)
    if flag is None and last is not None and "final/flag.txt" in last.namelist():
        flag = last.read("final/flag.txt").decode().strip()
    assert flag, "khong tim thay flag"
    print(f"\n[+] Chain length: {len(seen)} archives")
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
