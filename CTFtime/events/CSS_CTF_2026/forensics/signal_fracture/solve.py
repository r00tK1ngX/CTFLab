#!/usr/bin/env python3
"""
CSS CTF Semester 2 2026: Return of Nexus
Challenge: Signal Fracture (Digital Forensics)
Solver: Extracts NXFR fragments from KBR17_relay.img and KBR17_uplink.pcap,
        validates SHA-256 against relay.db catalog, reassembles the emergency burst,
        and retrieves the flag from final_message.txt.
"""

import struct
import hashlib
import sqlite3
import tarfile
import io
import os
import re

BASE_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.join(BASE_DIR, "src")
PCAP_PATH = os.path.join(SRC_DIR, "KBR17_uplink.pcap")
IMG_PATH = os.path.join(SRC_DIR, "KBR17_relay.img")

# Expected SHA-256 hashes from scheduler catalog (session 0x6E2C17A9)
EXPECTED_CATALOG = {
    0: "fdde3a6dc2c9d43e0bbf21b1e90d1214d5776405397ab54426ff7bb6bec8831d",
    1: "82fc22cae997c805035ef22fd98c260c626c67aaaef45301236bc549897e47ae",
    2: "5cd4fd1f9bdc1360dc272362ee421b4f62f2818c7d68332440042c3e46b8f732",
    3: "3258da54f56a49e79a1719d9145a6cd82691a0d2b10a9a1e8782e9cacf507dc6",
    4: "4e86900e878981dcaec4e63b381395496598282d68f2a63e578350bdccfe7daa",
    5: "27ffcedf5e0e4bbec59c36c662aa1397d729c9a8bcd6005131a048856efb3e58",
    6: "fa9dbecb99768ea4d8470546b270845127278e797e09f71073df7e5658bdabae",
    7: "a9d2e70930248e74b776c1db737637d2e2a354308d216921225216288a94b7d0",
}

def solve():
    fragments = {}

    # 1. Parse PCAP
    print("[*] Harvesting NXFR frames from uplink capture (pcap)...")
    with open(PCAP_PATH, "rb") as f:
        gh = f.read(24)
        while True:
            ph = f.read(16)
            if len(ph) < 16:
                break
            ts_sec, ts_usec, incl_len, orig_len = struct.unpack("<IIII", ph)
            raw = f.read(incl_len)
            if len(raw) > 42:
                udp_payload = raw[42:]
                if udp_payload.startswith(b"NXFR"):
                    magic, session_id, seq, total_frags, payload_len, crc32 = struct.unpack(">4sIHHII", udp_payload[:20])
                    payload = udp_payload[20:20 + payload_len]
                    if session_id == 0x6E2C17A9:
                        h = hashlib.sha256(payload).hexdigest()
                        if EXPECTED_CATALOG.get(seq) == h:
                            print(f"  [+] PCAP validated: Fragment {seq}/{total_frags} (SHA256: {h[:16]}...)")
                            fragments[seq] = payload

    # 2. Parse Raw Relay Image (Spool & Cache)
    print("[*] Carving unallocated spool ring and cache from relay disk image...")
    with open(IMG_PATH, "rb") as f:
        img_data = f.read()

    pos = 0
    while True:
        idx = img_data.find(b"NXFR", pos)
        if idx == -1:
            break
        if idx + 20 <= len(img_data):
            magic, session_id, seq, total_frags, payload_len, crc32 = struct.unpack(">4sIHHII", img_data[idx:idx + 20])
            payload = img_data[idx + 20: idx + 20 + payload_len]
            if len(payload) == payload_len and session_id == 0x6E2C17A9:
                h = hashlib.sha256(payload).hexdigest()
                if EXPECTED_CATALOG.get(seq) == h and seq not in fragments:
                    print(f"  [+] IMG carved: Fragment {seq}/{total_frags} (SHA256: {h[:16]}...)")
                    fragments[seq] = payload
        pos = idx + 4

    print(f"[*] Total fragments recovered: {len(fragments)}/8")
    assert len(fragments) == 8, "Missing fragments!"

    # 3. Assemble and decompress tar.gz archive
    reassembled_archive = b"".join(fragments[i] for i in range(8))
    print(f"[*] Reassembled emergency burst archive ({len(reassembled_archive)} bytes)")

    with tarfile.open(fileobj=io.BytesIO(reassembled_archive), mode="r:gz") as tar:
        msg_file = tar.extractfile("final_message.txt")
        msg = msg_file.read().decode("utf-8")
        print("\n--- [RECOVERED MESSAGE] ---")
        print(msg.strip())
        print("---------------------------\n")

        match = re.search(r"CSSCTF\{[^}]+\}", msg)
        if match:
            flag = match.group(0)
            print(f"[+] Captured Flag: {flag}")
            return flag

if __name__ == "__main__":
    solve()
