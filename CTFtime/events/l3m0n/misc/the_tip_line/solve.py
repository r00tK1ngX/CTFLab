#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE TIP LINE - THE MENTALIST EPISODE 2 (Misc, l3m0nCTF) - solve

Chuỗi giải:
 1. unseal.py (tool của CBI Records, scrypt n=131072) mở file sealed bằng
      seal = flag EP1  L3m0n{34ed8ffb576461f4758511b909556c9c}
      name = LANTERN MOTH            (tên trên index card EX-14, bỏ "ASK FOR ..." và ngoặc kép)
 2. TL-1131 = Vigenere (key 9 ký tự, crack bằng IC + chi-square). Bản ghi có 1 nhóm
    5 chữ bị đọc lặp lại ("The line dropped ... read the group before again") ->
    phải bỏ nhóm lặp ở đầu dòng 23 thì mới thẳng cột khoá.
 3. Plaintext TL-1131 cho reference dạng NATO; ghép lại -> flag.
 4. TL-1164A (21/11) là kẻ mạo danh, và dòng register chứa 'reference'
    L3m0n{m0th_t0_th3_fl4m3} do jkeller nhập năm 2014 => DECOY.

Chạy: python3 solve.py
"""
import collections
import csv
import re
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
SEALED = SRC / "tip_line_06-1147.sealed"
OUT = SRC / "released"

EP1_SEAL = "L3m0n{34ed8ffb576461f4758511b909556c9c}"   # evidence seal của exhibit EX-14
CARD_NAME = "LANTERN MOTH"                              # "ASK FOR \"LANTERN MOTH\"" -> bỏ phần chỉ dẫn

NATO = {
    "ZERO": "0", "ONE": "1", "TWO": "2", "THREE": "3", "FOUR": "4", "FIVE": "5",
    "SIX": "6", "SEVEN": "7", "EIGHT": "8", "NINE": "9",
    "ALPHA": "A", "BRAVO": "B", "CHARLIE": "C", "DELTA": "D", "ECHO": "E", "FOXTROT": "F",
    "GOLF": "G", "HOTEL": "H", "INDIA": "I", "JULIETT": "J", "KILO": "K", "LIMA": "L",
    "MIKE": "M", "NOVEMBER": "N", "OSCAR": "O", "PAPA": "P", "QUEBEC": "Q", "ROMEO": "R",
    "SIERRA": "S", "TANGO": "T", "UNIFORM": "U", "VICTOR": "V", "WHISKEY": "W",
    "XRAY": "X", "YANKEE": "Y", "ZULU": "Z",
}
ENG = {"A": 8.167, "B": 1.492, "C": 2.782, "D": 4.253, "E": 12.702, "F": 2.228,
       "G": 2.015, "H": 6.094, "I": 6.966, "J": 0.153, "K": 0.772, "L": 4.025,
       "M": 2.406, "N": 6.749, "O": 7.507, "P": 1.929, "Q": 0.095, "R": 5.987,
       "S": 6.327, "T": 9.056, "U": 2.758, "V": 0.978, "W": 2.36, "X": 0.15,
       "Y": 1.974, "Z": 0.074}


# ---------------------------------------------------------------- 1. unseal
def unseal() -> Path:
    sys.path.insert(0, str(SRC))
    import unseal as tool                      # tool chính thức đi kèm đề
    written = tool.release(SEALED.read_bytes(), EP1_SEAL, CARD_NAME, str(OUT))
    for p in written:
        print("[+] released: %s (%d byte)" % (Path(p).name, Path(p).stat().st_size))
    return OUT


# ------------------------------------------------- 2. doc transcripts -> groups
def read_groups(text: str, which: int):
    """Tách các nhóm 5 chữ của khối TL-1131 (which=0) hoặc TL-1164A (which=1)."""
    blocks = re.split(r"TL-1164A\s+Tue", text)
    out = []
    for line in blocks[which].splitlines():
        m = re.match(r"^\s*(\d+)\s+((?:[A-Z]{5}\s*)+)$", line)
        if m:
            out.append([int(m.group(1)), "".join(m.group(2).split())])
    return out


# ------------------------------------------------------ 3. pha Vigenere (key 9)
def idx_of_coincidence(s: str) -> float:
    c = collections.Counter(s)
    n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0.0


def find_key_len(s: str, lo=2, hi=30) -> int:
    return max(range(lo, hi + 1),
               key=lambda k: sum(idx_of_coincidence(s[i::k]) for i in range(k)) / k)


def crack_vigenere(s: str, k: int) -> str:
    key = []
    for i in range(k):
        col = s[i::k]
        best = (-1.0, 0)
        for sh in range(26):
            dec = "".join(chr((ord(c) - 65 - sh) % 26 + 65) for c in col)
            score = sum(ENG[c] * dec.count(c) for c in string.ascii_uppercase) / len(dec)
            if score > best[0]:
                best = (score, sh)
        key.append(chr(65 + best[1]))
    return "".join(key)


def vigenere(s: str, key: str) -> str:
    return "".join(chr((ord(c) - 65 - (ord(key[i % len(key)]) - 65)) % 26 + 65)
                   for i, c in enumerate(s))


# ------------------------------------------------------------- 4. giai NATO
_WORDS = sorted(NATO, key=len, reverse=True)


def nato(text: str) -> str:
    out, i = [], 0
    while i < len(text):
        for w in _WORDS:
            if text.startswith(w, i):
                out.append(NATO[w])
                i += len(w)
                break
        else:
            raise ValueError("chuỗi NATO không khớp tại %d: %r" % (i, text[i:i + 16]))
    return "".join(out)


def main() -> int:
    unseal()

    text = (OUT / "transcripts.txt").read_text()

    # -- TL-1131: bo nhom bi doc lap lai (dong 23 mo lai bang nhom cuoi dong 22)
    g = read_groups(text, 0)
    raws = [x[1] for x in g]
    if raws[21][-5:] == raws[22][:5]:
        print("[+] TL-1131: bỏ nhóm lặp %r ở đầu dòng 23" % raws[22][:5])
        raws[22] = raws[22][5:]
    cipher = "".join(raws)
    k = find_key_len(cipher)
    key = crack_vigenere(cipher, k)
    plain = vigenere(cipher, key)
    assert plain.startswith("FORTHEAGENTONTHEMARSHCASE"), plain[:40]
    print("[+] TL-1131: key=%r (len %d), %d chữ, plaintext hợp lệ" % (key, k, len(cipher)))
    (SRC / "tl1131_plain.txt").write_text(plain)

    # -- TL-1164A: cung Vigenere, key là tên riêng của nguồn tin
    g2 = read_groups(text, 1)
    plain2 = vigenere("".join(x[1] for x in g2), "LANTERNMOTH")
    assert plain2.startswith("THISISLANTERNMOTHAGAIN"), plain2[:40]
    (SRC / "tl1164a_plain.txt").write_text(plain2)
    print("[+] TL-1164A: key='LANTERNMOTH', plaintext hợp lệ")

    # -- reference trong TL-1131
    ref = nato(plain.split("REFERENCEBEGINS")[1].split("REFERENCEENDS")[0])
    # -- tên phải hỏi (dùng cho episode sau)
    spelled = plain.split("ISPELLIT")[1].split("THEREFERENCE")[0]
    spelled = spelled.replace("FIRSTNAME", "").replace("SURNAME", "")
    name = nato(spelled)

    print("[*] Nguồn tin tự xác thực trong TL-1131: 'if anyone calls after tonight using my name it is not me'")
    print("[*] TL-1164A (21/11) là kẻ mạo danh -> đòi CURTIS DRAY, và register ghi reference do jkeller nhập 2014")
    with open(OUT / "call_log.csv") as f:
        for row in csv.DictReader(f):
            if row["ref"] == "TL-1164A":
                decoy = re.search(r"L3m0n\{.*?\}", row["summary"])
                print("[!] DECOY trong register: %s (entered_by=%s, entered_at=%s)"
                      % (decoy.group(0) if decoy else "?", row["entered_by"], row["entered_at"]))

    flag = "L3m0n{%s}" % ref.lower()
    print("[+] reference (NATO) : %s" % ref)
    print("[+] name to ask for  : %s" % name)
    print("[FLAG] %s" % flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
