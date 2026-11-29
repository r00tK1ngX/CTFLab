#!/usr/bin/env python3
"""
The Vantage Signal — Chain of Locks (l3m0nCTF 2026, Crypto)

7 lock long nhau tren cung mot alphabet 36 ky tu: a-z0-9.
Plaintext cua lock truoc la KEY cua lock sau (khong co key an ngoai chain).

  L1 Polybius 6x6 (khong key)      -> comet
  L2 Vigenere (key = L1)           -> pulsar
  L3 Caesar 36 (shift = len(L2))   -> nebula
  L4 XOR hex (key = L3 ascii)      -> quasar
  L5 Columnar transposition (kw=L4)-> meteor
  L6 Affine mod 36 (a=len(L2)-1, b=sum(L5) mod 36) -> singularity
  L7 Vigenere (key = L6)           -> 32 hex = noi dung flag

Chay: python3 solve.py
"""
AL = "abcdefghijklmnopqrstuvwxyz0123456789"          # 36 ky tu, a..9
GRID = ["abcdef", "ghijkl", "mnopqr", "stuvwx", "yz0123", "456789"]


def i(c):
    return AL.index(c.lower())


def vig_dec(ct, key):
    """Tru Vigenere tren alphabet 36 ky tu: p = (c - k) mod 36."""
    return "".join(AL[(i(c) - i(key[n % len(key)])) % 36] for n, c in enumerate(ct))


def polybius(pairs):
    return "".join(GRID[int(p[0]) - 1][int(p[1]) - 1] for p in pairs.split())


def caesar_dec(ct, shift):
    return "".join(AL[(i(c) - shift) % 36] for c in ct)


def xor_hex(hexstr, key):
    kb = key.encode()
    return bytes(b ^ kb[n % len(kb)] for n, b in enumerate(bytes.fromhex(hexstr))).decode()


def columnar_dec(ct, kw):
    """Ma tran 1 hang: ghi ciphertext theo thu tu cot da sort theo keyword,
    doc lai theo thu tu cot goc."""
    order = sorted(range(len(kw)), key=lambda c: (kw[c], c))
    cols = [""] * len(kw)
    for pos, col in enumerate(order):
        cols[col] = ct[pos]
    return "".join(cols)


def affine_dec(ct, a, b):
    a_inv = pow(a, -1, 36)               # a=5 -> 29 vi 5*29 = 145 = 1 mod 36
    return "".join(AL[(a_inv * (i(c) - b)) % 36] for c in ct)


def main():
    k1 = polybius("13 33 31 15 42")
    print(f"[1] Polybius 6x6           -> {k1}")

    k2 = vig_dec("R8XWTT", k1)
    print(f"[2] Vigenere(key={k1})   -> {k2}")

    shift = len(k2)                      # "the shift ... in the length of the last word"
    k3 = caesar_dec("TKH0RG", shift)
    print(f"[3] Caesar 36 (shift={shift})    -> {k3}")

    k4 = xor_hex("1f1003060d13", k3)
    print(f"[4] XOR ascii(key={k3})  -> {k4}")

    k5 = columnar_dec("TOMREE", k4)
    print(f"[5] Columnar(kw={k4})    -> {k5}")

    a = (shift - 1) % 36                 # multiplier = shift - 1 = 5
    b = sum(i(c) for c in k5) % 36       # additive = sum(pos of previous key) = 34
    k6 = affine_dec("QC120R8LCVK", a, b)
    print(f"[6] Affine(a={a}, b={b})     -> {k6}")

    body = vig_dec("O9LGMH3SNU0I8QHRKAMDPZMHKILP5KAX", k6)
    print(f"[7] Vigenere(key={k6}) -> {body}")

    flag = f"L3m0n{{{body}}}"
    assert len(body) == 32 and all(ch in "0123456789abcdef" for ch in body)
    print(f"\n[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    main()
