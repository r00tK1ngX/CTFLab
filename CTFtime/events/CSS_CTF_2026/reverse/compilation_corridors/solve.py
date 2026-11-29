#!/usr/bin/env python3
"""
[CSS CTF 2026] [DEMO] Compilation corridors
Category: Reverse Engineering
Vulnerability: Plaintext Flag / Hardcoded String Literal in ELF .rodata Section (CWE-312)
Author: r00tK1ngX // DTU_CTF
"""

import re
import sys
import subprocess
from pathlib import Path

BINARY_PATH = Path(__file__).parent / "src" / "challenge"

def exploit():
    print(f"[*] Analyzing binary target: {BINARY_PATH}")
    if not BINARY_PATH.exists():
        print(f"[-] Target binary not found at {BINARY_PATH}")
        sys.exit(1)

    # Method 1: Extract string literals using 'strings' command
    result = subprocess.run(["strings", str(BINARY_PATH)], capture_output=True, text=True)
    match = re.search(r"css\{[^}]+\}", result.stdout)
    if match:
        flag = match.group(0)
        print(f"[+] Flag extracted from .rodata string table: {flag}")
        with open("flag.txt", "w") as f:
            f.write(flag + "\n")
        return flag

    # Method 2: Direct raw byte scan of ELF file
    with open(BINARY_PATH, "rb") as f:
        content = f.read()
    match = re.search(rb"css\{[^}]+\}", content)
    if match:
        flag = match.group(0).decode("utf-8")
        print(f"[+] Flag found in raw bytes: {flag}")
        with open("flag.txt", "w") as f:
            f.write(flag + "\n")
        return flag

    print("[-] Flag not found in binary.")
    sys.exit(1)

if __name__ == "__main__":
    exploit()
