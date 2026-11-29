#!/usr/bin/env python3
"""
emulaSON - l3m0nCTF (reverse)

yolo.png la mot polyglot JPEG + ELF64 (ELF carve tu offset 104470).
Binary la mot VM 8-bit voi 17 opcode, bytecode nam trong .rodata @0x20c0
(496 instruction x 4 byte), opcode bi ma hoa bang XOR voi counter + key
8 byte tu bien doi ("SON\x11\x22\x33DU", byte dau = 'S' hoac 'R' neu
bi ptrace -> anti-debug).

Sau khi VM chay xong, buffer output 32 byte tai [rsp+0xb0] duoc tron qua
4 vong T() (rol + XOR "SON") roi memcmp voi hang so tai 0x20a0.

Script nay:
  1. Mo phong lai VM (da validate tung buoc voi binary that qua gdb).
  2. Nghich dao phan tron (hoan toan kha nghich) de tim output buffer
     ma VM phai sinh ra.
  3. Dung Z3 chay symbolic VM de tim 32 byte body cua flag.
"""
import sys
from z3 import BitVec, BitVecVal, Solver, sat, LShR, If

BIN = "./src/emulason"
d = open(BIN, "rb").read()

CODE = d[0x20C0:0x2880]          # 496 * 4 byte bytecode
TARGET = d[0x20A0:0x20C0]        # 32 byte digest dich
KEYS_INIT = d[0x2031:0x2039]     # "SON\x11\x22\x33DU"  (byte0 -> 'S')
SONG = d[0x2084:0x2087]          # b"SON"

assert len(CODE) == 0x1F0 * 4 and len(TARGET) == 32


# ----------------------------------------------------------------------------
# 1. Mo phong VM (concrete)
# ----------------------------------------------------------------------------
def emu(body):
    mem = list(body)     # [rsp+0x90] : input 32 byte
    out = [0] * 32       # [rsp+0xb0] : output 32 byte
    reg = [0] * 8        # [rsp+0x88] : 8 thanh ghi 8-bit
    key = list(KEYS_INIT)
    err = 0
    r11 = 0
    for cnt in range(0x1F0):
        b0, b1, b2, b3 = CODE[cnt * 4:cnt * 4 + 4]
        op = (b0 ^ cnt ^ key[b0 & 7]) & 0x1F
        if op > 0x10:                       # opcode sai -> co loi
            key[0] ^= 0xFF
            err ^= 1
            r11 = 1
        else:
            a, bb = b1 & 7, b2 & 7
            if op == 0:   reg[a] = mem[b2 & 0x1F]            # LOAD
            elif op == 1: out[b1 & 0x1F] = reg[b2 & 7]       # STORE
            elif op == 2: reg[a] ^= reg[bb]                  # XOR
            elif op == 3: reg[a] = (reg[a] + reg[bb]) & 0xFF # ADD
            elif op == 4: reg[a] = (reg[a] - reg[bb]) & 0xFF # SUB
            elif op == 5:                                    # ROL imm
                c = b3 & 7
                reg[a] = ((reg[a] << c) | (reg[a] >> (8 - c))) & 0xFF if c else reg[a]
            elif op == 6:                                    # ROR imm
                c = b3 & 7
                reg[a] = ((reg[a] >> c) | (reg[a] << (8 - c))) & 0xFF if c else reg[a]
            elif op == 7:   reg[a], reg[bb] = reg[bb], reg[a]  # SWAP
            elif op == 8:   reg[a] ^= b3                     # XORI
            elif op == 9:   reg[a] = (reg[a] + b3) & 0xFF    # ADDI
            elif op == 10:  reg[a] = reg[bb]                 # MOV
            elif op == 11:  reg[a] = 1 if reg[a] == reg[bb] else 0  # EQ
            elif op == 12:  reg[a] = (reg[a] + 1) & 0xFF     # INC
            elif op == 13:  reg[a] = (reg[a] - 1) & 0xFF     # DEC
            elif op == 14:  reg[a] &= b3                     # ANDI
            elif op == 15:  break                            # HALT
        # tail: cap nhat key giai ma (r13 = b1 + opcode, r9 = b2)
        key[(b0 + 1) & 7] ^= ((b1 + op) & 0xFF)
        key[(b0 + 3) & 7] = (key[(b0 + 3) & 7] + b2) & 0xFF
    return out, (err, r11)


# ----------------------------------------------------------------------------
# 2. Phan tron sau VM: out[0:16]=H0, out[16:32]=H1
#    s1 = T(H1,r0) ^ H0 ; s2 = T(s1,r1) ^ H1
#    s3 = T(s2,r2) ^ s1 ; s4 = T(s3,r3) ^ s2 ; digest = s3 || s4
#    voi T(st, r)[i] = rol(st[i], (r+i)%7+1) ^ "SON"[(r+i)%3]
# ----------------------------------------------------------------------------
def _rol(v, c):
    return ((v << c) | (v >> (8 - c))) & 0xFF if c else v


def T_concrete(st, rnd):
    return [_rol(st[i], (rnd + i) % 7 + 1) ^ SONG[(rnd + i) % 3] for i in range(16)]


def mix_concrete(outb):
    H0, H1 = list(outb[:16]), list(outb[16:])
    s1 = [x ^ y for x, y in zip(T_concrete(H1, 0), H0)]
    s2 = [x ^ y for x, y in zip(T_concrete(s1, 1), H1)]
    s3 = [x ^ y for x, y in zip(T_concrete(s2, 2), s1)]
    s4 = [x ^ y for x, y in zip(T_concrete(s3, 3), s2)]
    return bytes(s3 + s4)


def mix_inverse(digest):
    s3, s4 = list(digest[:16]), list(digest[16:])
    s2 = [x ^ y for x, y in zip(s4, T_concrete(s3, 3))]   # s4 = T(s3,r3)^s2
    s1 = [x ^ y for x, y in zip(s3, T_concrete(s2, 2))]   # s3 = T(s2,r2)^s1
    H1 = [x ^ y for x, y in zip(s2, T_concrete(s1, 1))]   # s2 = T(s1,r1)^H1
    H0 = [x ^ y for x, y in zip(s1, T_concrete(H1, 0))]   # s1 = T(H1,r0)^H0
    return bytes(H0 + H1)


# ----------------------------------------------------------------------------
# 3. Symbolic VM voi Z3
# ----------------------------------------------------------------------------
def _rol_sym(v, c):
    if c == 0:
        return v
    return ((v << c) | LShR(v, 8 - c)) & 0xFF


def solve_body(required, printable=True, timeout_ms=600000):
    s = Solver()
    s.set("timeout", timeout_ms)
    mem = [BitVec(f"m{i}", 8) for i in range(32)]
    out = [BitVecVal(0, 8) for _ in range(32)]
    reg = [BitVecVal(0, 8) for _ in range(8)]
    key = list(KEYS_INIT)

    for cnt in range(0x1F0):
        b0, b1, b2, b3 = CODE[cnt * 4:cnt * 4 + 4]
        op = (b0 ^ cnt ^ key[b0 & 7]) & 0x1F
        assert op <= 0x10, f"opcode khong hop le tai {cnt}"
        a, bb = b1 & 7, b2 & 7
        if op == 0:   reg[a] = mem[b2 & 0x1F]
        elif op == 1: out[b1 & 0x1F] = reg[b2 & 7]
        elif op == 2: reg[a] = reg[a] ^ reg[bb]
        elif op == 3: reg[a] = reg[a] + reg[bb]
        elif op == 4: reg[a] = reg[a] - reg[bb]
        elif op == 5: reg[a] = _rol_sym(reg[a], b3 & 7)
        elif op == 6:
            c = b3 & 7
            reg[a] = _rol_sym(reg[a], 8 - c) if c else reg[a]
        elif op == 7: reg[a], reg[bb] = reg[bb], reg[a]
        elif op == 8: reg[a] = reg[a] ^ b3
        elif op == 9: reg[a] = reg[a] + b3
        elif op == 10: reg[a] = reg[bb]
        elif op == 11: reg[a] = If(reg[a] == reg[bb], 1, 0)
        elif op == 12: reg[a] = reg[a] + 1
        elif op == 13: reg[a] = reg[a] - 1
        elif op == 14: reg[a] = reg[a] & b3
        elif op == 15: break
        key[(b0 + 1) & 7] ^= ((b1 + op) & 0xFF)
        key[(b0 + 3) & 7] = (key[(b0 + 3) & 7] + b2) & 0xFF

    for i in range(32):
        s.add(out[i] == required[i])
    if printable:
        for i in range(32):
            s.add(mem[i] >= 0x20, mem[i] <= 0x7E)

    print("[*] Dang giai bang Z3 ...")
    if s.check() != sat:
        return None
    m = s.model()
    return bytes([m.eval(mem[i], model_completion=True).as_long() for i in range(32)])


def main():
    required = mix_inverse(TARGET)
    print("[*] Digest dich   :", TARGET.hex(" "))
    print("[*] VM output can :", required.hex(" "))
    assert mix_concrete(required) == TARGET, "mix_inverse sai"

    body = solve_body(required)
    if body is None:
        print("[-] Z3 khong tim duoc nghiem printable, thu khong gioi han ASCII ...")
        body = solve_body(required, printable=False)
    assert body is not None, "khong tim duoc nghiem"

    flag = "L3m0n{" + body.decode("latin1") + "}"
    print(f"[+] Body ({len(body)} byte): {body!r}")
    print(f"[+] FLAG: {flag}")

    # kiem tra doc lap: emulator + mix phai ra dung digest dich
    chk = mix_concrete(emu(body)[0])
    print("[*] Verify local :", "OK" if chk == TARGET else "FAIL")
    if chk != TARGET:
        sys.exit(1)


if __name__ == "__main__":
    main()
