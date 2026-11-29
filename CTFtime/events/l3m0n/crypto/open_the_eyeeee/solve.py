#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OPEN THE EYEEEE!! - L3m0nCTF 2026 (crypto)

Bộ công cụ trích xuất + chẩn đoán cho payload zero-width trong description.
CHƯA ra flag: xem notes.md phần "TRẠNG THÁI" để biết đã loại trừ những gì.

Dùng:
    python3 solve.py            # trích xuất + in thống kê
    python3 solve.py show 12    # in lưới 12 cột
"""
import sys
from collections import Counter

RAW = "src/description_raw.txt"
ZW = {0x200B, 0x200C}          # ZWSP, ZWNJ
CYCLE = ['\U0001F600', '\U0001F31F', '\U0001F388', '\U0001F340', '\U0001F98B',
         '\U0001F308', '\U0001F3B5', '\U0001F349', '\U0001F43C', '\u2728']


def load():
    return open(RAW, encoding="utf-8").read().strip()


def groups(raw):
    """Danh sách (emoji_index, run_bits). Emoji luôn là CYCLE[i % 10]."""
    out, i = [], 0
    while i < len(raw):
        if raw[i] in CYCLE:
            j, run = i + 1, ""
            while j < len(raw) and ord(raw[j]) in ZW:
                run += "1" if ord(raw[j]) == 0x200C else "0"
                j += 1
            if run:
                out.append((CYCLE.index(raw[i]), run))
            i = j
        else:
            i += 1
    return out


def values(raw):
    return [int(r, 2) for _, r in groups(raw)]


def ioc(seq):
    c = Counter(seq)
    n = len(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def bigram_ioc(seq):
    bg = Counter(zip(seq, seq[1:]))
    n = len(seq) - 1
    return sum(v * (v - 1) for v in bg.values()) / (n * (n - 1))


def main():
    raw = load()
    g = groups(raw)
    V = [int(r, 2) for _, r in g]
    print("raw chars      :", len(raw))
    print("emoji          :", sum(1 for c in raw if c in CYCLE))
    print("zw chars       :", sum(1 for c in raw if ord(c) in ZW))
    print("groups (5 bits):", len(V), " | do dai run:", Counter(len(r) for _, r in g))
    print("value range    :", min(V), "..", max(V), " distinct:", len(set(V)), " 0 xuat hien:", 0 in V)
    print("phan bo        :", sorted(Counter(V).items()))
    print("IoC unigram    : %.4f   (English ~0.066, random/18 ~0.056)" % ioc(V))
    print("IoC bigram     : %.4f   (English 156 ky tu ~0.0092, shuffle ~0.0041)" % bigram_ioc(V))
    A, B = V[0::2], V[1::2]
    print("IoC bigram A(even) %.4f | B(odd) %.4f" % (bigram_ioc(A), bigram_ioc(B)))
    print("shift-24 match : %.3f  (English cung do dai ~0.07)" %
          (sum(1 for i in range(len(V) - 24) if V[i] == V[i + 24]) / (len(V) - 24)))
    print()
    print("values A1Z26  :", "".join(chr(64 + v) for v in V))
    print()
    if len(sys.argv) > 2 and sys.argv[1] == "show":
        w = int(sys.argv[2])
        for k in range(0, len(V), w):
            print("".join(chr(64 + v) for v in V[k:k + w]))


if __name__ == "__main__":
    main()
