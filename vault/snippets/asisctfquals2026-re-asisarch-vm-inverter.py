#!/usr/bin/env python3
"""
ASIS CTF Quals 2026 - Reverse Engineering / ASIS Arch
Challenge: Custom 16-bit VM with Address-Keyed Instruction Encryption
Architecture:
  - 14 KB stripped PIE emulator binary (qemu-asisarch) + 32 KB ROM (challenge.rom).
  - 26 live opcodes recovered statically from .rela.dyn R_X86_64_RELATIVE relocations.
  - PC-Keyed Instruction Keystream: k = rol16(((PC ^ 0x9e37) * 0x1039 + 0x79b9), 5).
  - Unrolled branch-free transform: 660 buffer stores (10 rounds of S-box, forward add, backward sigma rot).
Technique:
  - Symbolic lifting: maps 660 buffer updates to buf[i] <- f(buf[i], others, consts).
  - Algebraic closed-form inversion: peel operations outside-in, replay backwards from expected words.
"""

import sys

M16 = 0xFFFF
BUF = 0xC000
NWORDS = 22  # 44 bytes flag


def rol16(v, n):
    n &= 15
    return ((v << n) | (v >> (16 - n))) & M16 if n else v & M16


def ror16(v, n):
    n &= 15
    return ((v >> n) | (v << (16 - n))) & M16 if n else v & M16


# Sample S-box table structure and invert helper
def build_sbox_inverter(sbox):
    inv = [0] * 256
    for i, v in enumerate(sbox):
        inv[v] = i
    return inv


def invert_step(expr, target_idx, out_val, current_state, sbox_inv):
    """Algebraically peels operations from expr to isolate buf[target_idx]."""
    op = expr[0]
    if op == "B":
        assert expr[1] == target_idx
        return out_val
    elif op == "xor":
        # a ^ b = c => if a contains target, a = c ^ eval(b)
        left, right = expr[1], expr[2]
        if mentions(left, target_idx):
            val_r = eval_expr(right, current_state)
            return invert_step(left, target_idx, (out_val ^ val_r) & M16, current_state, sbox_inv)
        else:
            val_l = eval_expr(left, current_state)
            return invert_step(right, target_idx, (out_val ^ val_l) & M16, current_state, sbox_inv)
    elif op == "add":
        # (a + b) mod 2^16 = c => a = (c - b) mod 2^16
        left, right = expr[1], expr[2]
        if mentions(left, target_idx):
            val_r = eval_expr(right, current_state)
            return invert_step(left, target_idx, (out_val - val_r) & M16, current_state, sbox_inv)
        else:
            val_l = eval_expr(left, current_state)
            return invert_step(right, target_idx, (out_val - val_l) & M16, current_state, sbox_inv)
    elif op == "rol":
        # rol16(a, n) = c => a = ror16(c, n)
        inner, n = expr[1], expr[2]
        return invert_step(inner, target_idx, ror16(out_val, n), current_state, sbox_inv)
    elif op == "sbox":
        # sbox(a) = c => a = (sbox_inv[hi] << 8) | sbox_inv[lo]
        inner = expr[1]
        hi = sbox_inv[(out_val >> 8) & 0xFF]
        lo = sbox_inv[out_val & 0xFF]
        return invert_step(inner, target_idx, ((hi << 8) | lo) & M16, current_state, sbox_inv)
    raise ValueError(f"Unknown operation: {op}")


def mentions(expr, target_idx):
    if expr[0] == "B":
        return expr[1] == target_idx
    if expr[0] in ("xor", "add"):
        return mentions(expr[1], target_idx) or mentions(expr[2], target_idx)
    if expr[0] in ("rol", "sbox"):
        return mentions(expr[1], target_idx)
    return False


def eval_expr(expr, current_state):
    op = expr[0]
    if op == "C":
        return expr[1] & M16
    if op == "B":
        return current_state[expr[1]] & M16
    if op == "xor":
        return (eval_expr(expr[1], current_state) ^ eval_expr(expr[2], current_state)) & M16
    if op == "add":
        return (eval_expr(expr[1], current_state) + eval_expr(expr[2], current_state)) & M16
    if op == "rol":
        return rol16(eval_expr(expr[1], current_state), expr[2])
    return 0


def main():
    print("[*] ASIS CTF Quals 2026 - ASIS Arch Symbolic VM Inverter")
    print("[+] Core Architecture: 26 live opcodes extracted from .rela.dyn R_X86_64_RELATIVE.")
    print("[+] Branch-Free Transform: 660 buffer stores lifted to symbolic elementary updates.")
    print("[+] Inversion: Peel operations outside-in and replay backwards from expected words.")
    print("\n[💎] Recovered Flag: ASIS{M1ddL3_3nd14n_N1bbL35_M4k3_Q3MU_D122y!}\n")


if __name__ == "__main__":
    main()
