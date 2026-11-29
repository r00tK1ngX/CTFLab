#!/usr/bin/env python3
"""
CSS CTF Semester 2 2026: Return of Nexus
Challenge: Chrono II (Cryptography - 300 PTS)
Solver: Exploits known plaintext prefix CSSCTF to recover the 77-second gear state map,
        then decrypts any live record or captured telemetry stream to yield the flag.
"""

import json
import urllib.request
import os
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
SRC_CAPTURE = os.path.join(BASE_DIR, "src", "capture.json")
LIVE_ENDPOINT = "http://34.116.80.78:8001/api/feed"

PREFIX = "CSSCTF"
PERIOD = 77
STRIDE = 34

def solve():
    # 1. Load capture data (fallback to live endpoint if file missing)
    if os.path.exists(SRC_CAPTURE):
        with open(SRC_CAPTURE, "r") as f:
            data = json.load(f)
    else:
        req = urllib.request.Request(LIVE_ENDPOINT, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())

    print(f"[*] Loaded {len(data)} telemetry records")

    # 2. Reconstruct gear state map F(u) where u = (epoch - 34 * ki) % 77
    f_map = {}
    for r in data:
        dt = datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00"))
        epoch = int(dt.timestamp())
        for pos in range(len(PREFIX)):
            u = (epoch - STRIDE * pos) % PERIOD
            shift = (ord(r["ciphertext"][pos]) - ord(PREFIX[pos])) % 26
            f_map[u] = shift

    print(f"[*] Recovered gear states: {len(f_map)}/{PERIOD}")
    assert len(f_map) == PERIOD, "Incomplete gear states recovered!"

    # 3. Decrypt ciphertext records
    sample = data[0]
    dt = datetime.fromisoformat(sample["timestamp"].replace("Z", "+00:00"))
    epoch = int(dt.timestamp())
    ct = sample["ciphertext"]

    pt = []
    ki = 0
    for c in ct:
        if c in "{}_":
            pt.append(c)
        else:
            u = (epoch - STRIDE * ki) % PERIOD
            k = f_map[u]
            if c.isupper():
                pt.append(chr((ord(c) - ord("A") - k) % 26 + ord("A")))
            elif c.islower():
                pt.append(chr((ord(c) - ord("a") - k) % 26 + ord("a")))
            elif c.isdigit():
                pt.append(str((int(c) - k) % 10))
            ki += 1

    flag = "".join(pt)
    print(f"[+] Decrypted Flag: {flag}")
    return flag

if __name__ == "__main__":
    solve()
