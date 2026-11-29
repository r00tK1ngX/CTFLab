#!/usr/bin/env python3
"""
[CSS CTF 2026] [DEMO] Compiled (TryHackMe Port)
Category: Reverse Engineering
Vulnerability: scanf format string parsing & hardcoded strcmp target in binary logic
Author: r00tK1ngX // DTU_CTF
"""

import subprocess
import sys
from pathlib import Path

BINARY_PATH = Path(__file__).parent / "src" / "Compiled"

def solve():
    print(f"[*] Testing binary target: {BINARY_PATH}")
    if not BINARY_PATH.exists():
        print(f"[-] Binary not found at {BINARY_PATH}")
        sys.exit(1)

    # Flag / password discovered through static assembly & logic analysis
    password = "DoYouEven_init"
    print(f"[*] Supplying payload to binary: '{password}'")

    proc = subprocess.run(
        [str(BINARY_PATH)],
        input=password + "\n",
        capture_output=True,
        text=True
    )

    print(f"[*] Binary Output: {proc.stdout.strip()}")
    if "Correct!" in proc.stdout:
        print(f"[+] SUCCESS! Verified password / flag: {password}")
        with open("flag.txt", "w") as f:
            f.write(password + "\n")
        return password
    else:
        print("[-] Verification failed.")
        sys.exit(1)

if __name__ == "__main__":
    solve()
