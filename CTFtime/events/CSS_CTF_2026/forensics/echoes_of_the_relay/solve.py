#!/usr/bin/env python3
"""
Challenge: Echoes of the Relay (CSS CTF 2026 - Forensics)
Vulnerability / Solution:
1. 'relay_backup.img' is an ext4 filesystem image.
2. Sleuth Kit 'fls -r' reveals a deleted file at inode 25: 'operator/Documents/emergency_note.txt'.
3. Extracting inode 25 with 'icat' reveals a note from operator NX-17 containing:
   - Archive password: 'severance2101'
   - Hint: "I attached the recovery package to the diagnostic image before the node went offline. Look beyond what the image viewer shows you."
4. Inode 24 is 'operator/Pictures/relay_status.png'. Binwalk reveals an appended encrypted zip archive at offset 19274.
5. Extracting the zip using password 'severance2101' reveals 'transmission/core_recovery.txt' containing:
   CSSCTF{d3l3t3d_d03snt_m34n_g0n3}
"""

import subprocess
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_PATH = os.path.join(BASE_DIR, "src", "relay_backup.img")
PNG_PATH = os.path.join(BASE_DIR, "src", "relay_status.png")
OUT_DIR = os.path.join(BASE_DIR, "src", "extracted")
FLAG_PATH = os.path.join(BASE_DIR, "flag.txt")

def solve():
    print("[*] Inspecting ext4 image with fls...")
    fls_res = subprocess.run(["fls", "-r", IMG_PATH], capture_output=True, text=True)

    # Inode 25: emergency_note.txt (deleted)
    print("[*] Carving deleted inode 25 (emergency_note.txt)...")
    icat_note = subprocess.run(["icat", IMG_PATH, "25"], capture_output=True, text=True)
    note_text = icat_note.stdout
    print("[+] Recovered note:\n" + note_text)

    # Parse password
    pw_match = re.search(r"archive password\s*=\s*(\S+)", note_text)
    password = pw_match.group(1) if pw_match else "severance2101"
    print(f"[+] Found password: {password}")

    # Extract inode 24: relay_status.png
    print("[*] Carving inode 24 (relay_status.png)...")
    with open(PNG_PATH, "wb") as f:
        subprocess.run(["icat", IMG_PATH, "24"], stdout=f)

    # Extract appended zip archive
    print(f"[*] Extracting password-protected archive using 7z with password '{password}'...")
    subprocess.run(["7z", "x", f"-p{password}", PNG_PATH, f"-o{OUT_DIR}", "-y"], capture_output=True)

    # Read extracted files
    flag = None
    for root, _, files in os.walk(OUT_DIR):
        for f in files:
            path = os.path.join(root, f)
            with open(path, "r", errors="ignore") as fp:
                content = fp.read()
                m = re.search(r"(CSSCTF\{[^}]+\})", content)
                if m:
                    flag = m.group(1)
                    break
        if flag:
            break

    if flag:
        print(f"[+] FLAG CAPTURED: {flag}")
        with open(FLAG_PATH, "w") as f:
            f.write(flag + "\n")
        return flag
    else:
        print("[-] Flag not found.")
        return None

if __name__ == "__main__":
    solve()
