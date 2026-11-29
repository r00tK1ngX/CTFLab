#!/usr/bin/env python3
"""
Pointer Overflow CTF 2026 - Reverse Engineering 100 (Wave 1)
Challenge: Excavation (ID: 119)
Game: "Sepulchure of the Undying" (Fictional 16-bit RPG)

File Format Analysis:
- Header (12 bytes):
    - Magic (4 bytes): 0x9ee1c721
    - Version/Flags (4 bytes): 0x0200 0x0200
    - File size (4 bytes uint32-LE)
- Payload (offset 12 to EOF):
    - Encrypted with an 8-byte repeating XOR key.
    - Key for team.sav: 0x20878e9ae732336e
- Decrypted Structure:
    - Character Name
    - Inventory items array (count = 16):
        Each item has ID, flags, name length + name, desc length + desc.
    - Journal / Diary entries (S1D01, S1D07, S1D12)
    - S1D12 Clue:
      "Something in the reliquary is speaking to me.
       I notice its voice most in the items I've collected in a particular order.
       First things first, I think."
    - Token Recovery:
      Extract first character ("First things first") of each of the 16 items in order.
      Result: LBCA3XXNQWLC7K7L
"""

import sys
import os

def decrypt_save(file_path: str, key: bytes) -> bytes:
    with open(file_path, "rb") as f:
        data = f.read()
    payload = data[12:]
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(payload)])

def extract_token_from_team_save(team_save_path: str) -> str:
    key = bytes.fromhex("20878e9ae732336e")
    dec = decrypt_save(team_save_path, key)
    
    # Locate all 16 item records starting after inventory count
    inv_count_idx = dec.find(b"\x00\x00\x10\x00")
    start = inv_count_idx + 4 if inv_count_idx != -1 else 0
    items = []
    for i in range(16):
        pattern = bytes([0x10, i])
        idx = dec.find(pattern, start)
        if idx != -1:
            name_len = dec[idx + 4]
            name = dec[idx + 5 : idx + 5 + name_len].decode("utf-8", errors="replace")
            desc_len = dec[idx + 5 + name_len]
            desc = dec[idx + 7 + name_len : idx + 7 + name_len + desc_len].decode("utf-8", errors="replace")
            items.append((i, name, desc))
            start = idx + 5 + name_len
    
    # "First things first" -> First character of each item name
    token_chars = [name[0] for _, name, _ in items]
    token = "".join(token_chars)
    return token

def main():
    save_path = os.path.join(os.path.dirname(__file__), "team.sav")
    if not os.path.exists(save_path):
        save_path = "team.sav"
    
    print("[*] Decrypting team.sav...")
    token = extract_token_from_team_save(save_path)
    print(f"[+] Recovered Token: {token}")
    print(f"[+] Flag Format:     POCTF{{{token}}}")

if __name__ == "__main__":
    main()
