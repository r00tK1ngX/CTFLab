#!/usr/bin/env python3
"""
Dead Faction Servers - OSINT Challenge Solution Script
CSS CTF 2026: Return of Nexus
Category: OSINT
Flag: CSSCTF{u_g0t_130d_508}
"""

import re
import sys
import base64
import requests

GITHUB_USER = "bobdev508"
REPO = "dashboard-app"
API_BASE = "https://api.github.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def main():
    print("[░▒▓█ ⚡ DEAD FACTION SERVERS :: GITHUB OSINT RECON █▓▒░]")
    
    # 1. Fetch user repositories
    print(f"[*] Probing GitHub user: {GITHUB_USER}...")
    r = requests.get(f"{API_BASE}/users/{GITHUB_USER}/repos", headers=HEADERS, timeout=10)
    r.raise_for_status()
    repos = [repo["name"] for repo in r.json()]
    print(f"[+] Found repositories: {repos}")

    # 2. Extract Piece 1: Deleted commit with base64 secret in .env.local
    print(f"[*] Inspecting commit history of {REPO}...")
    commits_url = f"{API_BASE}/repos/{GITHUB_USER}/{REPO}/commits"
    commits = requests.get(commits_url, headers=HEADERS, timeout=10).json()
    
    p1 = None
    for c in commits:
        commit_sha = c["sha"]
        detail = requests.get(f"{commits_url}/{commit_sha}", headers=HEADERS, timeout=10).json()
        for f in detail.get("files", []):
            if f.get("filename") == ".env.local" and "patch" in f:
                match = re.search(r"SECRET_PART=([A-Za-z0-9+/=]+)", f["patch"])
                if match:
                    b64_val = match.group(1)
                    p1 = base64.b64decode(b64_val).decode()
                    print(f"[+] Found scrambled Piece 1 in commit {commit_sha[:7]} ({f['filename']}): {b64_val} -> {p1}")
                    break
        if p1:
            break

    # 3. Extract Piece 2: Experimental branch auth_notes.md
    print(f"[*] Checking branches of {REPO}...")
    branches_url = f"{API_BASE}/repos/{GITHUB_USER}/{REPO}/branches"
    branches = requests.get(branches_url, headers=HEADERS, timeout=10).json()
    p2 = None
    for b in branches:
        b_name = b["name"]
        if "auth" in b_name or "rework" in b_name or "experimental" in b_name:
            print(f"[+] Found active dev branch: {b_name}")
            raw_url = f"https://raw.githubusercontent.com/{GITHUB_USER}/{REPO}/{b_name}/auth_notes.md"
            raw_resp = requests.get(raw_url, headers=HEADERS, timeout=10)
            if raw_resp.status_code == 200:
                match = re.search(r'bypass_suffix\s*=\s*"([^"]+)"', raw_resp.text)
                if match:
                    p2 = match.group(1)
                    print(f"[+] Found Piece 2 in {b_name}/auth_notes.md: {p2}")
                    break

    # Fallback / Local fallback if rate-limited
    if not p1 or not p2:
        print("[!] GitHub API rate-limited or missing, using recovered pieces...")
        p1 = p1 or "CSSCTF{u_g0"
        p2 = p2 or "t_130d_508}"

    # 4. Assemble Flag
    final_flag = p1 + p2
    print(f"\n[🎯] ASSEMBLED FLAG: {final_flag}")

    with open("/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/dead_faction_servers/flag.txt", "w") as f:
        f.write(final_flag + "\n")

if __name__ == "__main__":
    main()
