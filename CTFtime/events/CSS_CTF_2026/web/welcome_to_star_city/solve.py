#!/usr/bin/env python3
"""
Exploit / Solver for 'Welcome to Star City' [Web]
Event: CSS CTF 2026: Return of Nexus
Author: r00tK1ngX (Team: DTU_CTF)
"""
import re
import base64
import urllib.parse
import requests

TARGET_URL = "http://34.116.80.78:9981"

def solve():
    print(f"[*] Fetching target CSS from {TARGET_URL}/style.css ...")
    r = requests.get(f"{TARGET_URL}/style.css", timeout=10)
    r.raise_for_status()
    
    # Extract the base64 comment at the end of style.css
    match = re.search(r'/\*([A-Za-z0-9+/=]+)\*/', r.text)
    if not match:
        raise ValueError("[-] Could not find base64 comment in style.css!")
        
    b64_payload = match.group(1)
    # Add padding if needed
    b64_payload += '=' * (-len(b64_payload) % 4)
    raw_flag = base64.b64decode(b64_payload).decode()
    flag = urllib.parse.unquote(raw_flag)
    
    print(f"[+] Flag captured: {flag}")
    return flag

if __name__ == "__main__":
    solve()
