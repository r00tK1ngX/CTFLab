#!/usr/bin/env python3
"""
The Vantage Signal (L3m0nCTF 2026, id 41, Crypto) — Complete Solver

Alphabet chung: a-z then 0-9 (36 ky tu).
6 voice giai ra 32 ky tu trong {4..9, a..j}:
  [1] Polybius 6x6 (bo 77,88,99)        -> 988e
  [2] Vigenere mod 36 (key = "orbit")    -> 76d7b
  [3] Atbash mod 36                      -> ib69cc74d
  [4] XOR 0x2A                           -> 6d9
  [5] Interval 4 (1-based pos 4,8..24)   -> 6ijica
  [6] Affine mod 36 (a=5, b=8)           -> fecfd

Noi 6 voice (ASSEMBLY NOTE) -> "988e76d7bib69cc74d6d96ijicafecfd"
Voice 7: acrostic 4 doan (Vantage/Officers/Instruments/Deep) = "VOID" -> count = 4.
Caesar shift -4 mod 36 tren chuoi 32 ky tu -> "544a32937e725883092952efe86ba8b9" (32 hex).
Flag: L3m0n{544a32937e725883092952efe86ba8b9}
"""
import json
import os
import subprocess
import sys

AL = "abcdefghijklmnopqrstuvwxyz0123456789"
GRID = ["abcdef", "ghijkl", "mnopqr", "stuvwx", "yz0123", "456789"]
FRAG = {
    "1": "66 88 65 99 77 65 15",
    "2": "LNEFU",
    "3": "18DA77CF6",
    "4": "1c4e13",
    "5": "HBR6OIGIF1CJFNOIB9MC0O2A",
    "6": "72S7X",
}
BOARD = "https://play.l3m0nctf.xyz/board/the_vantage_signal"
COOKIE = "__Host-session=632cee56-eb71-4759-b68e-a22060ba1554.mY6gOZhnepM-7jF-GMwA4XE9uxI"


def idx(c):
    return AL.index(c.lower())


def v1(pairs=FRAG["1"]):
    return "".join(
        GRID[int(p[0]) - 1][int(p[1]) - 1]
        for p in pairs.split()
        if p[0] in "123456" and p[1] in "123456"
    )


def vig_dec(ct, key="orbit"):
    return "".join(AL[(idx(c) - idx(key[n % len(key)])) % 36] for n, c in enumerate(ct))


def atbash36(ct):
    return "".join(AL[35 - idx(c)] for c in ct)


def v4(hexstr=FRAG["4"]):
    return bytes(b ^ 0x2A for b in bytes.fromhex(hexstr)).decode()


def v5(frag=FRAG["5"]):
    return "".join(frag[k] for k in range(3, len(frag), 4)).lower()


def affine_dec(ct, a=5, b=8):
    ai = pow(a, -1, 36)
    return "".join(AL[(ai * (idx(c) - b)) % 36] for c in ct)


def v7_acrostic():
    return "VOID"


def caesar_dec(s, shift):
    return "".join(AL[(idx(c) - shift) % 36] for c in s)


def main():
    p1 = v1()
    p2 = vig_dec(FRAG["2"], "orbit")
    p3 = atbash36(FRAG["3"])
    p4 = v4()
    p5 = v5()
    p6 = affine_dec(FRAG["6"], a=5, b=8)

    print(f"[1] Polybius 6x6            -> {p1}")
    print(f"[2] Vigenere (key='orbit')  -> {p2}")
    print(f"[3] Atbash 36               -> {p3}")
    print(f"[4] XOR 0x2A                -> {p4}")
    print(f"[5] Every 4th (1-based)     -> {p5}")
    print(f"[6] Affine (5,8) mod 36     -> {p6}")

    assembled = p1 + p2 + p3 + p4 + p5 + p6
    v7 = v7_acrostic()
    shift = len(v7)
    body = caesar_dec(assembled, shift)
    flag = f"L3m0n{{{body}}}"

    print(f"[*] Assembled (32 chars)    -> {assembled}")
    print(f"[7] Acrostic                -> {v7} (count={shift})")
    print(f"[*] Final Caesar (-{shift} mod 36) -> {body}")
    assert len(body) == 32 and all(ch in "0123456789abcdef" for ch in body)
    print(f"\n[+] FLAG: {flag}")
    return flag


def submit(flag, cid=41):
    csrf_path = "/tmp/csrf.txt"
    csrf = open(csrf_path).read().strip() if os.path.exists(csrf_path) else ""
    payload = json.dumps({"challenge_id": cid, "submission": flag})
    return subprocess.run(
        [
            "curl", "-s", "-X", "POST",
            "https://play.l3m0nctf.xyz/api/v1/challenges/attempt",
            "-H", f"Cookie: {COOKIE}",
            "-H", "Content-Type: application/json",
            "-H", f"CSRF-Token: {csrf}",
            "-H", f"Referer: {BOARD}",
            "-d", payload,
        ],
        capture_output=True,
        text=True,
    ).stdout


if __name__ == "__main__":
    flag = main()
    if "--submit" in sys.argv:
        print(submit(flag))
