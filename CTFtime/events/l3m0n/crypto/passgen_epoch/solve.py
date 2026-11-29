#!/usr/bin/env python3
"""
Passgen Epoch - l3m0nCTF 2026 (Crypto)

Loi: generator_5.py dung PRNG khong an toan (Python Mersenne Twister) voi
seed = int(time.time()).  Keystream = randint(0,255) lap lai theo seed, nen
chi can biet timestamp la giai duoc.

Y tuong: telemetry noi tool chay trong thang 10/2026 => khong gian seed chi
~2.7M gia tri => brute force toan bo.  Loc nhanh theo tinh "printable" cua
plaintext (van ban incident report), roi giai ma toan bo va tim L3m0n{...}.

Chay: python3 solve.py
"""
import calendar
import random
import sys
import time

CT_PATH = "src/encrypted_3.txt"

# Thang 10/2026 (UTC) +- 1 ngay de phu moi timezone (server co the dung local time)
START = calendar.timegm((2026, 9, 30, 0, 0, 0))
END = calendar.timegm((2026, 11, 2, 0, 0, 0))

HEAD = 4          # so byte kiem tra cuc nhanh (giai doan 1)
PROBE = 64        # so byte cham diem (giai doan 2)
NEED = 56         # >= 56/64 printable thi coi la ung vien


def printable(b):
    return b in (9, 10, 13) or 32 <= b <= 126


def keystream_bytes(seed, n):
    """randint(0,255) cua CPython = _randbelow(256) = getrandbits(9) + rejection."""
    r = random.Random(seed)
    out = []
    for _ in range(n):
        while True:
            v = r.getrandbits(9)
            if v < 256:
                break
        out.append(v)
    return bytes(out)


def main():
    ct = bytes.fromhex(open(CT_PATH).read().strip())
    print(f"[*] ciphertext: {len(ct)} byte | seed range: {START}..{END} "
          f"({END - START:,} seeds)")

    t0 = time.time()
    cands = []
    for seed in range(START, END):
        r = random.Random(seed)
        ok = True
        for i in range(HEAD):
            while True:
                v = r.getrandbits(9)
                if v < 256:
                    break
            if not printable(ct[i] ^ v):
                ok = False
                break
        if ok:
            cands.append(seed)
    print(f"[*] stage 1 (first {HEAD} byte printable): {len(cands)} ung vien "
          f"trong {time.time() - t0:.1f}s")

    # stage 2: cham diem 64 byte
    hits = []
    for seed in cands:
        ks = keystream_bytes(seed, min(PROBE, len(ct)))
        pt = bytes(c ^ k for c, k in zip(ct, ks))
        if sum(printable(b) for b in pt) >= NEED:
            hits.append(seed)
    print(f"[*] stage 2 (>= {NEED}/{PROBE} printable): {len(hits)} ung vien")

    # stage 3: giai ma toan bo, tim flag
    for seed in hits:
        pt = bytes(c ^ k for c, k in zip(ct, keystream_bytes(seed, len(ct))))
        txt = pt.decode("latin1")
        print(f"[+] seed = {seed}  (UTC {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(seed))}, "
              f"ICT {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(seed + 7 * 3600))})")
        print("-" * 70)
        print(txt)
        print("-" * 70)
        if "L3m0n{" in txt:
            flag = txt[txt.index("L3m0n{"):].split("}")[0] + "}"
            print(f"[+] FLAG: {flag}")
            return flag

    print("[-] khong tim thay flag")
    return None


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
