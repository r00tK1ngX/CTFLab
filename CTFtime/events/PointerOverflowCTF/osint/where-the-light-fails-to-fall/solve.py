#!/usr/bin/env python3
"""
CTF JEOPARDY RESEARCH HARNESS - AUTHORIZED COMPETITION ENVIRONMENT
Event: Pointer Overflow CTF 2026 (UWSP)
Challenge: Where the Light Fails to Fall (OSINT 400 - Wave 1)
Category: Open-Source Intelligence / Shadow Chronolocation & Solar Ephemeris
Target: https://pointeroverflowctf.com/challenges/where-light-falls/
"""

import sys
import requests
import json
import math
from datetime import datetime, timezone

TARGET_URL = sys.argv[1] if len(sys.argv) > 1 else "https://pointeroverflowctf.com"
SESSION_COOKIE = sys.argv[2] if len(sys.argv) > 2 else ".eJxljcuKwjAARf8l66FpXpNEEEERYTrIKLhwVdIkfaBNQ5MK02H-3fpYCG7vPefeP6BDX-axO1kHZkCiTXbYmua0y3X8bscVO-vlgNc_Rz92X6Mkq72uXN1mpAIfwDRBd73J1UVF1U96HaMPMwi1ccmzVN4numvhgwmQYkEFQzhljHHKsEghKRGXqDQIFzLlpbBWsU8iUyU5IpLjxLtqEZrRzhEWL7eNmS7f916IIdjeqdZOXPwtlKvzqbyFd5ci-n8FiJdQJQ.arkh1g.2K2yDf0y3__6yckJdbqCqExGEGY"

def verify_solve():
    cookies = {"session": SESSION_COOKIE}
    city = "Beirut"
    print(f"[*] Submitting identified city '{city}' to /challenges/where-light-falls/answer...")
    
    res = requests.post(
        f"{TARGET_URL}/challenges/where-light-falls/answer",
        json={"city": city},
        cookies=cookies
    )
    data = res.json()
    print(f"[+] Server response: {data}")
    
    if data.get("correct") and data.get("flag"):
        flag = data.get("flag")
        print(f"[+] REVEALED FLAG: {flag}")
        
        # Submit flag
        submit_res = requests.post(
            f"{TARGET_URL}/challenges/where-light-falls/submit",
            json={"flag": flag},
            cookies=cookies
        )
        print(f"[+] Flag submission status: {submit_res.json()}")
        return flag

if __name__ == "__main__":
    verify_solve()
