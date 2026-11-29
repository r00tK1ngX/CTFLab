#!/usr/bin/env python3
"""
Automated exploit and solver for FLAPPY BOARD (Reverse Engineering, 80 pts).
Reverse engineered protocol:
- Server: http://34.116.80.78:8765
- POST /api/attempt starts a 20-minute session.
- Rounds 1, 2, 3 have target scores 10, 20, 30.
- fast_solver (compiled C binary) deterministically solves the Flappy Bird physics.
- POST /api/complete submits the flap replay for each round.
- Upon Round 3 completion, flag is extracted and submitted to CTFd platform.
"""

import sys
import os
import time
import subprocess
import urllib.parse
import requests

try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

SERVER_URL = "http://34.116.80.78:8765"
FAST_SOLVER = "/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/reverse/flappy_board/fast_solver"
CTF_SESSION = "416d39f2-b14b-49fd-9ab5-7521dfe9bb16.vvimRAuurYXL91j9CHrJLIEdNqQ"
CSRF_TOKEN = "21f8aae1ce6a173581c9f71553235e93e6b8ff20d9693e344621dec2e71d3348"

def parse_kv(text):
    return {k: v[0] for k, v in urllib.parse.parse_qs(text).items()}

def run_solver(seed, target):
    proc = subprocess.run([FAST_SOLVER, str(seed), str(target)], capture_output=True, text=True)
    if proc.returncode != 0:
        raise Exception(f"Solver failed: {proc.stderr}")
    ticks = None
    flaps = None
    for line in proc.stdout.splitlines():
        if line.startswith("SUCCESS"):
            parts = line.split()
            for p in parts:
                if p.startswith("ticks="):
                    ticks = int(p.split("=")[1])
        elif line.startswith("FLAPS:"):
            flaps = line.split("FLAPS:")[1].strip()
    return ticks, flaps

def main():
    print("[*] Starting FLAPPY BOARD automated solver...")

    # Step 1: Wait for server slot
    token = None
    initial_data = None
    poll_count = 0

    while True:
        try:
            r = requests.post(f"{SERVER_URL}/api/attempt", data="", headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=5)
            if r.status_code == 200:
                print(f"[+] Server slot acquired! Response: {r.text}")
                initial_data = parse_kv(r.text)
                token = initial_data.get("token")
                break
            else:
                poll_count += 1
                if poll_count % 3 == 0:
                    print(f"[*] Waiting for server slot... (Poll {poll_count}, HTTP {r.status_code}: {r.text.strip()})", flush=True)
        except Exception as e:
            print(f"[!] Connection error: {e}", flush=True)
        time.sleep(2)

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Bearer {token}"
    }

    # Fetch initial attempt details via GET
    r = requests.get(f"{SERVER_URL}/api/attempt", headers=headers, timeout=5)
    print(f"[+] Attempt state: {r.text}", flush=True)
    state = parse_kv(r.text)

    round_num = int(state.get("round", 1))

    while round_num <= 3:
        target = int(state.get("target", round_num * 10))
        seed = int(state.get("seed", 1))
        wait_seconds = int(state.get("wait_seconds", 0))

        print(f"\n[=== ROUND {round_num} ===]", flush=True)
        print(f"[*] Target Score: {target}, Seed: {seed}, Wait Seconds: {wait_seconds}", flush=True)

        # Check departure wait
        if wait_seconds > 0:
            print(f"[*] Waiting {wait_seconds}s departure delay...", flush=True)
            time.sleep(wait_seconds + 1)

        print(f"[*] Computing optimal flightpath for seed={seed}, target={target}...", flush=True)
        ticks, flaps = run_solver(seed, target)
        print(f"[+] Solution found! Ticks: {ticks}, Flaps count: {len(flaps.split(',')) if flaps else 0}", flush=True)

        wait_ms = wait_seconds * 1000
        post_body = f"round={round_num}&wait_ms={wait_ms}&ticks={ticks}&score={target}&flaps={flaps}"

        print(f"[*] Submitting flight verification to /api/complete...", flush=True)
        r_comp = requests.post(f"{SERVER_URL}/api/complete", data=post_body, headers=headers, timeout=10)
        print(f"[+] Server response: {r_comp.text}", flush=True)

        res_data = parse_kv(r_comp.text)
        if "error" in res_data:
            print(f"[-] Error from server: {res_data['error']}", flush=True)
            if "departure" in res_data['error'].lower() or "wait" in res_data['error'].lower():
                print("[*] Re-waiting and retrying...", flush=True)
                time.sleep(5)
                continue
            sys.exit(1)

        if "flag" in res_data:
            flag = res_data["flag"]
            print(f"\n[🎯] FLAG RECOVERED: {flag}", flush=True)
            with open("/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/reverse/flappy_board/flag.txt", "w") as f:
                f.write(flag + "\n")
            
            # Submit to CTFd
            print("[*] Submitting flag to CTFd platform...", flush=True)
            submit_res = requests.post(
                "https://ctf.cybersecurity.sydney/api/v1/challenges/attempt",
                json={"challenge_id": 27, "submission": flag},
                headers={"Content-Type": "application/json", "CSRF-Token": CSRF_TOKEN},
                cookies={"session": CTF_SESSION},
                timeout=10
            )
            print(f"[+] CTFd response: {submit_res.text}", flush=True)
            break

        state = res_data
        round_num = int(state.get("round", round_num + 1))

if __name__ == "__main__":
    main()
