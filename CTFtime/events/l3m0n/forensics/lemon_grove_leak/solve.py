#!/usr/bin/env python3
"""
The Lemon Grove Leak - l3m0nCTF 2026 (Forensics)

Brief: "public GitHub repo cho storefront, da don dep commit truoc khi public".
=> Leak nam trong GIT HISTORY / branch khong nam tren main.

Repo: https://github.com/lilo-and-stitch-blues/lemon-grove-storefront
      (tim bang GitHub search API: "lemon grove storefront")

Lich su:
  583a485 Initial commit
  f9b9a54 Add product listing module
  d6938e4 Add checkout flow
  |-- feature/ci-and-config (origin): 219a33b WIP: add CI workflow
  |                                   24f83cd Add .gitattributes  <-- CHUA TOKEN
  `-- main: 4cf360b Configure CI and add .gitattributes  (ban da xoa token)
            867b908 Document CI in README
            6120158 Wire up product loading in entrypoint

Commit 24f83cd (chi ton tai tren remote branch feature/ci-and-config) co dong:
  "# staging webhook debug token, remove before merge: <base64>"
base64 -> flag.

Chay: python3 solve.py     (tu clone neu chua co)
"""
import base64
import os
import re
import subprocess
import sys

REPO = "https://github.com/lilo-and-stitch-blues/lemon-grove-storefront.git"
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "src", "lemon-grove-storefront")


def sh(*args, cwd=WORK):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True).stdout


def main():
    if not os.path.isdir(os.path.join(WORK, ".git")):
        print("[*] cloning", REPO)
        subprocess.run(["git", "clone", REPO, WORK], check=True)

    # 1. Cac ref ma GitHub con tra ve (main + remote branches)
    print("[*] refs:")
    print(sh("git", "for-each-ref", "--format=%(refname:short) %(objectname:short)"))

    print("[*] graph:")
    print(sh("git", "log", "--all", "--graph", "--oneline", "--decorate"))

    # 2. Quet TOAN BO patch cua MOI ref (ke ca branch khong merge vao main)
    print("[*] scanning all refs for secrets ...")
    patches = sh("git", "log", "--all", "-p")
    hits = []
    for line in patches.splitlines():
        if not line.startswith("+"):
            continue
        for m in re.finditer(r"(token|secret|password|api[_-]?key)[^\n]{0,80}", line, re.I):
            hits.append(line.strip())
            break
    for h in dict.fromkeys(hits):
        print("   ", h)

    # 3. Tim chuoi base64 trong cac dong nghi van roi giai ma
    for line in dict.fromkeys(hits):
        for tok in re.findall(r"[A-Za-z0-9+/]{20,}={0,2}", line):
            try:
                dec = base64.b64decode(tok, validate=True).decode()
            except Exception:
                continue
            if dec.startswith("L3m0n{"):
                flag = dec.strip()
                print(f"\n[+] base64 token : {tok}")
                print(f"[+] decoded      : {flag}")
                return flag

    # 4. Fallback: grep truc tiep trong moi commit
    for commit in sh("git", "rev-list", "--all").split():
        out = subprocess.run(["git", "show", f"{commit}:.gitattributes"], cwd=WORK,
                             capture_output=True, text=True).stdout
        m = re.search(r"(L3m0n\{[^}]*\}|[A-Za-z0-9+/]{20,}={0,2})", out)
        if m:
            tok = m.group(1)
            try:
                dec = base64.b64decode(tok, validate=True).decode()
            except Exception:
                dec = tok
            if dec.startswith("L3m0n{"):
                print(f"[+] commit {commit[:7]} -> {dec}")
                return dec.strip()

    print("[-] khong tim thay flag")
    return None


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
