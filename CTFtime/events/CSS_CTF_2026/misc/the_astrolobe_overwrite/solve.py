#!/usr/bin/env python3
"""
Challenge: The Astrolobe Overwrite (CSS CTF 2026 - Misc / PWN / Reverse)
Author Mindset & Exploit:
- Custom Bytecode VM with rolling key K and self-mutating instruction table
- 3 Rings of the Astrolabe:
    Ring 1: Non-linear permutation field w[i] = f(v[i])
    Ring 2: Coupled wave recurrence across 4 state coordinates
    Ring 3: Elliptic Curve E: y^2 = x^3 + 17x + 43 (mod 65521)
- Solved unique state: v = (1, 218, 59611, 783)
- Synchronized with dynamic beacon: R[i] = (v[i] + beacon) % 65521
- Cycle budget: 112 <= total_cycles <= 128 (targeted 114)
"""

import sys
import re
from pwn import *

P = 65521
V_SOL = [1, 218, 59611, 783]

class VMAssembler:
    def __init__(self):
        self.K = 0x5a
        self.table = [0x10, 0x20, 0x30, 0x35, 0x40, 0x50, 0x7f, 0xff]
        self.R = [0, 0, 0, 0]
        self.cycles = 0
        self.code = bytearray()

    def emit(self, opcode, dst=0, src=0, imm=0):
        if opcode not in self.table:
            raise ValueError(f"Opcode {hex(opcode)} not in table {self.table}")
        idx = self.table.index(opcode)

        b0 = (self.K ^ idx) & 0xff
        b1 = dst & 0x3
        b2 = ((imm >> 8) & 0xff) | (src & 0x3)
        b3 = imm & 0xff

        self.code.extend([b0, b1, b2, b3])

        K_next = (31 * self.K + (self.R[0] & 0xff)) & 0xff

        if opcode == 0x10:    # MOV_IMM
            self.R[dst] = imm % P
            self.cycles += 1
        elif opcode == 0x20:  # MOV_REG
            self.R[dst] = self.R[src]
            self.cycles += 1
        elif opcode == 0x30:  # ADD
            self.R[dst] = (self.R[dst] + self.R[src]) % P
            self.cycles += 2
        elif opcode == 0x35:  # SUB
            self.R[dst] = (self.R[dst] + P - self.R[src]) % P
            self.cycles += 2
        elif opcode == 0x40:  # XOR
            self.R[dst] = self.R[dst] ^ self.R[src]
            self.cycles += 2
        elif opcode == 0x7f:  # HALT
            self.cycles += 10

        self.K = K_next

        i0 = self.R[0] & 7
        i1 = self.R[1] & 7
        self.table[i0], self.table[i1] = self.table[i1], self.table[i0]

def build_payload(beacon):
    T = [(V_SOL[i] + beacon) % P for i in range(4)]
    vm = VMAssembler()

    # 50 padding instructions of XOR R[2], R[2] (cost = 100 cycles)
    for _ in range(50):
        vm.emit(0x40, dst=2, src=2)

    # 4 MOV_IMM instructions (cost = 4 cycles)
    vm.emit(0x10, dst=2, imm=T[2])
    vm.emit(0x10, dst=3, imm=T[3])
    vm.emit(0x10, dst=1, imm=T[1])
    vm.emit(0x10, dst=0, imm=T[0])

    # HALT instruction (cost = 10 cycles, total = 114)
    vm.emit(0x7f)

    return vm.code.hex()

def solve():
    HOST = "34.116.80.78"
    PORT = 7654

    log.info(f"Connecting to {HOST}:{PORT}...")
    io = remote(HOST, PORT)

    banner = io.recvuntil(b"Transmitting raw telemetry vector (hex max 512 bytes): ").decode()
    log.info(f"Received banner:\n{banner}")

    match = re.search(r"RELAY EPOCH BEACON: 0x([0-9A-Fa-f]+)", banner)
    if not match:
        log.error("Failed to parse beacon from banner!")
        return

    beacon = int(match.group(1), 16)
    log.success(f"Beacon synchronized: {hex(beacon)} ({beacon})")

    payload = build_payload(beacon)
    log.info(f"Sending payload ({len(payload)} hex chars / {len(payload)//2} bytes)...")

    io.sendline(payload.encode())

    resp = io.recvall(timeout=5).decode()
    log.success(f"Server response:\n{resp}")

    flag_match = re.search(r"(CSSCTF\{[^}]+\})", resp)
    if flag_match:
        flag = flag_match.group(1)
        log.success(f"FLAG CAPTURED: {flag}")
        with open("/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/misc/the_astrolobe_overwrite/flag.txt", "w") as f:
            f.write(flag + "\n")
        return flag
    else:
        log.warning("No flag found in response.")

if __name__ == "__main__":
    solve()
