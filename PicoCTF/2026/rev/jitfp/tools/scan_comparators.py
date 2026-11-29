#!/usr/bin/env python3
"""
JITFP - quet tinh trong binary: 65 comparator + bang con tro + mang permutation.

    python3 scan_comparators.py src/jitfp

Ghi chu: chi doc duoc phan TINH cua bai. Bang con tro ham trong file la RONG
(service tren host va vao luc runtime) => phan "wiring" phai lay bang gdb.
"""
import re
import struct
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "src/jitfp"
data = open(PATH, "rb").read()
print(f"[*] {PATH}: {len(data)} bytes")

# ---- ELF info co ban
print(f"[*] ELF class {'64' if data[4] == 2 else '32'}-bit, type {data[16]:#04x}"
      f" ({'PIE' if data[16] == 3 else 'EXEC'})")

# ---- 65 comparator: 80 7d fc XX   ==   cmpb $0xXX, -0x4(%rbp)
hits = [(m.start(), m.group(1)[0]) for m in re.finditer(rb"\x80\x7d\xfc(.)", data, re.S)]
print(f"\n[*] tim thay {len(hits)} comparator ('cmpb $0xXX, -0x4(%rbp)'):")
for off, ch in hits:
    c = chr(ch)
    tag = c if c.isprintable() else f"0x{ch:02x}"
    flag = "" if (c.isalnum() or c in "_{}") else "   <-- ngoai bo ky tu mong doi"
    print(f"    file_off=0x{off:06x}  char='{tag}'{flag}")

s = "".join(chr(c) for _, c in hits)
print(f"\n[*] tap ky tu: {s if len(s) < 80 else s[:80]}")

# ---- mang permutation: mang nho (uint8) gom 33 phan tu, gia tri < 33, la hoan vi
print("\n[*] do tim mang permutation (33 byte, la hoan vi cua 0..32):")
found = 0
for start in range(0, len(data) - 33):
    blk = data[start:start + 33]
    if sorted(blk) == list(range(33)):
        print(f"    ung vien tai file_off=0x{start:06x}: {list(blk)}")
        found += 1
        if found >= 5:
            print("    ... (gioi han 5 ung vien)")
            break
if not found:
    print("    khong thay (co the mang lon hon 33, hoac nam sau khi vap runtime)")

# ---- bang con tro 33 entry: vung ~33*8 byte toan 0 (chua duoc va)
print("\n[*] do tim bang con tro 33 entry (vung 264 byte toan 0x00):")
for m in re.finditer(rb"\x00{264}", data):
    print(f"    ung vien tai file_off=0x{m.start():06x}")
    break
else:
    print("    khong thay vung 264 byte 0 lien tuc")

print("\n[*] xong. Buoc tiep: chay tools/gdb_jitfp.py tren host co JIT service de lay wiring.")
