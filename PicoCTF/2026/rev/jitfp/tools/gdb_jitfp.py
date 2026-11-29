#!/usr/bin/env python3
"""
JITFP - GDB script: break tai indirect call, doc con tro JIT dang song, suy ra tung ky tu.

    gdb -q -x tools/gdb_jitfp.py ./jitfp            # chay tai cho
    gdb -q -x tools/gdb_jitfp.py --args ./jitfp     # hoac truyen tham so

Y tuong:
  1. Tinh PIE base luc runtime.
  2. Quet comparator (80 7d fc XX) trong vung .text dang map -> map[offset] = char.
  3. Dat breakpoint tai MOI lenh indirect call (call *%reg) trong binary.
  4. Moi hit: doc thanh ghi dich -> doi ve file offset qua PIE base -> tra map -> ky tu.
  5. In ra theo thu tu hit. Sau do hoan vi bang mang perm (xem scan_comparators.py).

Ghi chu: bang con tro trong file la RONG, service tren host va bang ptrace luc runtime,
nen chi doc duoc khi chay tren chinh host do. Bang bi xoay ~1s/lan -> breakpoint chi
dung tai thoi diem binary THUC SU goi, nen khong bi anh huong boi viec xoay.
"""
import gdb
import re
import struct

CHARS = []
ORDER = []


def pie_base():
    for line in gdb.execute("info proc mappings", to_string=True).splitlines():
        parts = line.split()
        if len(parts) >= 5 and "jitfp" in parts[-1] and "r-xp" in parts[1]:
            return int(parts[0], 16)
    # fallback: khoang dau tien co ten jitfp
    for line in gdb.execute("info proc mappings", to_string=True).splitlines():
        parts = line.split()
        if len(parts) >= 6 and "jitfp" in parts[-1]:
            return int(parts[0], 16)
    return None


def read_mem(addr, n):
    return gdb.selected_inferior().read_memory(addr, n).tobytes()


def scan_comparators(base, size):
    """quet vung .text: 80 7d fc XX -> {file_offset: char}"""
    mem = read_mem(base, size)
    out = {}
    for m in re.finditer(rb"\x80\x7d\xfc(.)", mem, re.S):
        out[m.start()] = m.group(1)[0]     # offset tu base == file offset cho .text
    gdb.write(f"[*] quet .text: {len(out)} comparator\n")
    return out


class IndirectCallBP(gdb.Breakpoint):
    """breakpoint tai lenh call *%reg, doc dich"""

    def __init__(self, addr, reg, comp_map, chatty=True):
        super().__init__(f"*{addr:#x}", internal=False)
        self.reg = reg
        self.comp_map = comp_map
        self.chatty = chatty
        self.silent = True

    def stop(self):
        try:
            target = int(gdb.parse_and_eval(f"${self.reg}"))
        except Exception:
            return False
        off = target - self.base
        ch = self.comp_map.get(off)
        tag = chr(ch) if ch else "?"
        ORDER.append((len(ORDER), off, tag, target))
        gdb.write(f"[hit {len(ORDER)-1:2d}] {self.reg}={target:#x} off={off:#x} char='{tag}'\n")
        return False        # khong dung lai, chay tiep


def find_indirect_calls():
    """disassemble toan binary, tim 'call *%r..'"""
    out = gdb.execute("disassemble", to_string=True) if False else None
    # quet tung symbol/function la khong can thiet: dung 'x/i' tren toan vung .text
    return None


def main():
    gdb.execute("set pagination off")
    gdb.execute("set confirm off")
    gdb.execute("set disassembly-flavor intel")
    try:
        gdb.execute("handle SIGALRM nostop noprint pass")
        gdb.execute("handle SIGCHLD nostop noprint pass")
    except Exception:
        pass

    gdb.execute("starti")
    base = pie_base()
    if base is None:
        gdb.write("[!] khong tim thay PIE base\n")
        return
    gdb.write(f"[*] PIE base = {base:#x}\n")
    gdb.execute("info files", to_string=True)

    # vung .text: lay tu 'info proc mappings' dong chua jitfp + r-xp
    maps = gdb.execute("info proc mappings", to_string=True).splitlines()
    tstart = tend = None
    for line in maps:
        parts = line.split()
        if len(parts) >= 5 and "jitfp" in parts[-1] and "r-xp" in parts[1]:
            tstart, tend = int(parts[0], 16), int(parts[1], 16)
            break
    if tstart is None:
        gdb.write("[!] khong thay vung .text\n")
        return
    comp = scan_comparators(tstart, tend - tstart)
    IndirectCallBP.base = tstart

    # tim cac lenh call *reg trong .text
    calls = []
    line_re = re.compile(r"0x([0-9a-f]+).*call\s+\*%?(r[a-z0-9]+)", re.I)
    for line in gdb.execute(f"disassemble {tstart:#x},{tend:#x}", to_string=True).splitlines():
        m = line_re.search(line)
        if m:
            calls.append((int(m.group(1), 16), m.group(2)))
    gdb.write(f"[*] tim thay {len(calls)} lenh indirect call:\n")
    for a, r in calls:
        gdb.write(f"      {a:#x}  call *%{r}\n")

    if not calls:
        gdb.write("[!] khong co indirect call -> binary co the da duoc va san; "
                  "thu chay tay roi disassemble vong kiem tra.\n")
        return

    for a, r in calls:
        IndirectCallBP(a, r, comp)

    gdb.write("[*] chay tiep ... (binary se hoi password)\n")
    try:
        gdb.execute("continue")
    except gdb.error as e:
        gdb.write(f"[*] continue ket thuc: {e}\n")

    gdb.write("\n===== KET QUA THEO THU TU HIT =====\n")
    for k, off, ch, target in ORDER:
        gdb.write(f"  hit {k:2d}  off={off:#08x}  char='{ch}'\n")
    seq = "".join(ch for _, _, ch, _ in ORDER)
    gdb.write(f"\n[*] chuoi theo thu tu hit   : {seq}   ({len(seq)} ky tu)\n")
    gdb.write("[*] CHUA xong: phai hoan vi lai bang mang perm (tools/scan_comparators.py)\n")


main()
