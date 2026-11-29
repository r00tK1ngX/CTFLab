#!/usr/bin/env python3
"""
[CSS CTF 2026] [DEMO] Secret Sentences
Category: Web Exploitation / Client-Side Cryptography
Vulnerability: Sensitive Data & Decryption Key Exposed in Client-Side JavaScript (CWE-312 / CWE-321)
Author: r00tK1ngX // DTU_CTF
"""

import requests
import re
import base64
import hashlib
from Cryptodome.Cipher import AES

TARGET_URL = "https://first-flag-secret-sentences.netlify.app/script.js"

def exploit():
    print("[*] Target:", TARGET_URL)
    print("[*] Fetching client-side script containing encrypted payload...")
    
    r = requests.get(TARGET_URL)
    if r.status_code != 200:
        print(f"[-] HTTP Error: {r.status_code}")
        return None
        
    js_code = r.text
    
    # Extract AES parameters from script.js
    iv_match = re.search(r'iv:\s*"([^"]+)"', js_code)
    key_match = re.search(r'key:\s*"([^"]+)"', js_code)
    ct_match = re.search(r'ciphertext:\s*"([^"]+)"', js_code)
    tag_match = re.search(r'tag:\s*"([^"]+)"', js_code)
    
    if not (iv_match and key_match and ct_match and tag_match):
        print("[-] Failed to extract AES parameters from script.")
        return None
        
    iv_b64 = iv_match.group(1)
    passphrase = key_match.group(1)
    ct_b64 = ct_match.group(1)
    tag_b64 = tag_match.group(1)
    
    print(f"[+] Extracted Key Passphrase: '{passphrase}'")
    print(f"[+] Extracted IV: {iv_b64}")
    print(f"[+] Extracted Ciphertext: {ct_b64}")
    print(f"[+] Extracted Tag: {tag_b64}")
    
    # Derive SHA-256 key from passphrase
    key = hashlib.sha256(passphrase.encode('utf-8')).digest()
    iv = base64.b64decode(iv_b64)
    ciphertext = base64.b64decode(ct_b64)
    tag = base64.b64decode(tag_b64)
    
    # AES-GCM Decrypt
    cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
    flag_bytes = cipher.decrypt_and_verify(ciphertext, tag)
    flag = flag_bytes.decode('utf-8')
    
    print(f"[+] Flag captured successfully: {flag}")
    with open("flag.txt", "w") as f:
        f.write(flag + "\n")
    return flag

if __name__ == "__main__":
    exploit()
