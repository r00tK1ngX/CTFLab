#!/usr/bin/env python3
"""
Triage script for SheruBhai (yolo.jpeg)
"""
import os
import subprocess
import sys

TARGET = "src/yolo.jpeg" if os.path.exists("src/yolo.jpeg") else ("yolo.jpeg" if os.path.exists("yolo.jpeg") else "src/yolo.jpeg")

def run_cmd(cmd):
    print(f"\n[+] Executing: {' '.join(cmd)}")
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30)
        print(res.stdout[:1500])
    except Exception as e:
        print(f"[-] Error: {e}")

def main():
    if not os.path.exists(TARGET):
        print(f"[-] Target '{TARGET}' not found in current directory: {os.getcwd()}")
        print("[!] Please place 'yolo.jpeg' here and re-run.")
        sys.exit(1)

    print(f"[*] Running initial triage on {TARGET}...")
    run_cmd(["file", TARGET])
    run_cmd(["exiftool", TARGET])
    run_cmd(["binwalk", TARGET])
    run_cmd(["strings", "-n", "8", TARGET])

if __name__ == "__main__":
    main()
