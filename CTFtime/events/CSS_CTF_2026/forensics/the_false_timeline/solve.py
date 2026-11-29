#!/usr/bin/env python3
"""
Forensics Solver for 'The False Timeline' [Forensics]
Event: CSS CTF 2026: Return of Nexus
Author: r00tK1ngX (Team: DTU_CTF)

Vulnerability / Core Insight:
- Attacker fabricated `relay.log` to frame KAI-7 at 03:17:03.
- `auth.log` proves KAI-7 already disconnected at 03:05:41 (session closed).
- `audit.log` and `metadata.db` reveal the true export occurred at epoch 4157543568 under session
  'aab0c8b2-f8b1-4f11-9a72-6d8123a1005a' (user svc-relay).
- Attacker timestomped .ekey-cache via `touch -r /etc/machine-id`.
- Reconstructing the true incident timeline derives the correct AES-GCM key to decrypt .ekey-cache.
"""
import os
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXTRACTED = os.path.join(BASE_DIR, "src", "extracted")

def derive_emergency_key(machine_id: str, session_uuid: str, event_epoch: int) -> bytes:
    material = f"{machine_id.strip()}|{session_uuid.strip()}|{int(event_epoch)}"
    return hashlib.sha256(material.encode('utf-8')).digest()

def solve():
    machine_id = "8f3b2a1c9e4d56781234abcd567890ef"
    session_uuid = "aab0c8b2-f8b1-4f11-9a72-6d8123a1005a"
    event_epoch = 4157543568

    cache_file = os.path.join(EXTRACTED, "var", "cache", "nexus", ".ekey-cache")
    with open(cache_file, "rb") as f:
        data = f.read()

    header = data[:8]  # b'NXKEY_V1'
    nonce = data[8:20]
    ciphertext = data[20:]

    key = derive_emergency_key(machine_id, session_uuid, event_epoch)
    aesgcm = AESGCM(key)
    flag_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    flag = flag_bytes.decode('utf-8')
    print(f"[+] Flag captured: {flag}")
    return flag

if __name__ == "__main__":
    solve()
