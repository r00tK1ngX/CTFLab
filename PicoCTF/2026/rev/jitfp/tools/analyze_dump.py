#!/usr/bin/env python3
"""
JITFP - phan LOCAL: tu dump cua solve_on_host.py -> password 33 ky tu.

    python3 tools/analyze_dump.py artifacts/run1.txt

Cach hoat dong:
  - Comparator thu i (0..64) nam tai file offset 0x11d5 + i*0x1d, moi ham
    chi chua 1 lenh dang ke: cmpb $0xXX, -0x4(%rbp)  (bytes 80 7d fc XX).
  - Bang JIT (33 slot) bi service va lai moi ~1 giay: tai giay thu j,
    slot perm[j] giu con tro DUNG cho vi tri j, cac slot khac la nhieu ngau nhien.
  - => snapshot thu k lay slot perm[k]  ==>  ky tu cua vi tri k.
  - Thu 33 do lech de chac chan; chon ung vien "giong flag" nhat.
"""
import re
import sys

CH = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}"
COMP0, STRIDE = 0x11D5, 0x1D
WRAPPERS = ("academy", "picoCTF", "picoctf")


def ch_of(off):
    d = off - COMP0
    if d < 0 or d % STRIDE:
        return "?"
    i = d // STRIDE
    return CH[i] if i < len(CH) else "?"


def parse(path):
    perm, snaps = None, []
    for ln in open(path, encoding="utf-8", errors="replace"):
        if ln.startswith("PERM "):
            perm = [int(x, 16) for x in ln.split()[1:]]
        elif ln.startswith("S "):
            p = ln.split()
            snaps.append([int(x, 16) for x in p[2:]])
    return perm, snaps


def score(s):
    v = 0
    if s.endswith("}"):
        v += 2
    if "{" in s:
        v += 1
    if any(s.startswith(w + "{") for w in WRAPPERS):
        v += 5
    if "?" in s:
        v -= 10
    return v


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "artifacts/run1.txt"
    perm, snaps = parse(path)
    if not perm or not snaps:
        sys.exit("ERR: dump khong hop le")
    print(f"[*] {len(snaps)} snapshot, perm la hoan vi 0..32: "
          f"{sorted(perm) == list(range(33))}")

    cands = []
    for c in range(len(snaps)):
        s = "".join(ch_of(snaps[(k + c) % len(snaps)][perm[k]]) for k in range(33))
        cands.append((score(s), c, s))
    cands.sort(reverse=True)

    print("\n[*] ung vien (diem giam dan):")
    for sc, c, s in cands[:5]:
        print(f"    offset={c:2d} score={sc:2d}  {s}")

    top = cands[0]
    if len(snaps) >= 33 and len(top[2]) == 33 and top[2].endswith("}") and "{" in top[2]:
        print(f"\n[+] PASSWORD ({len(top[2])} ky tu): {top[2]}")
        print(f"[+] FLAG     : {top[2]}")
        print("\n[*] Chay lai tren host de xac minh:"
              f"\n    ./ad7e550b '{top[2]}'   -> phai in 'Correct'")
    else:
        print("\n[!] Chua chac chan - can dump dai hon / chay lai")


main()
