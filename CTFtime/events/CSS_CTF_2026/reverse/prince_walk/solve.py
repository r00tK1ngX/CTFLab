#!/usr/bin/env python3
"""
Challenge: prince walk (CSS CTF 2026 - Reverse Engineering)
Vulnerability / Solution:
- The binary 'prince_walk' is an interactive game designed for PINCE (Linux Cheat Engine) Int32 memory-editing practice.
- The avatar starts at (1, 1) with target beacon at (999999, 999999).
- Subroutine at offset 0x2c52 checks if (X == 999999 && Y == 999999) and generates the mission complete message and flag.
- Calling fcn.00002c52(999999, 999999, buf, 128) yields: CSSCTF{P12INC3_0R_P1NC3?}
"""

import subprocess
import re
import os

BIN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "prince_walk")
FLAG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flag.txt")

GDB_SCRIPT = """
set disable-randomization on
set pagination off
set confirm off
break *0x555555555b4e
run
set $buf = (char*)malloc(256)
call ((int(*)(int, int, char*, unsigned long))0x555555556c52)(999999, 999999, $buf, 128)
printf "FLAG_OUTPUT: %s\\n", $buf
quit
"""

def solve():
    script_path = "/tmp/solve_prince.gdb"
    with open(script_path, "w") as f:
        f.write(GDB_SCRIPT)

    cmd = ["gdb", "-batch", "-x", script_path, BIN_PATH]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    match = re.search(r"(CSSCTF\{[^}]+\})", res.stdout)
    if match:
        flag = match.group(1)
        print(f"[+] Successfully captured flag: {flag}")
        with open(FLAG_PATH, "w") as f:
            f.write(flag + "\n")
        return flag
    else:
        print("[-] Flag not found in output:")
        print(res.stdout)
        return None

if __name__ == "__main__":
    solve()
