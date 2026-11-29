#!/usr/bin/env python3
# =============================================================================
# Operation BLACKHOLE 1..N — Africa battleCTF 2026 Qualifier (out context)
# Operator: r00tK1ngX | Team: DTU_CTF
# Mục đích: tự động rút ra đáp án cho "8 câu hỏi" từ CTF1.pcapng bằng tshark.
#   Chạy:  python3 solve.py [đường_dẫn_pcap]
# Lưu ý tác chiến: challenge có max_attempts=2 nhưng platform CHỈ CHẤM
#   (max_attempts - 1) lượt => KHÔNG dùng script này để submit mò.
# =============================================================================
import os
import re
import sys
import subprocess
from collections import Counter

PCAP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "src", "CTF1.pcapng")


def tshark(*args):
    cmd = ["tshark", "-r", PCAP, *args]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    return [ln for ln in out.splitlines() if ln.strip()]


def fields(display_filter, *flds):
    lines = tshark("-Y", display_filter, "-T", "fields", *(f"-e {f}" for f in flds))
    return [ln.split("\t") for ln in lines]


def main():
    if not os.path.exists(PCAP):
        sys.exit(f"[!] không thấy pcap: {PCAP}")

    print("=" * 74)
    print("[*] Operation BLACKHOLE — pcap survey:", PCAP)
    print("=" * 74)
    for ln in tshark("-q", "-z", "io,phs")[:12]:
        print("   ", ln)

    # --- Q1/Q2: attacker vs victim (theo hướng SYN) -------------------------
    syn = fields("tcp.flags.syn==1 && tcp.flags.ack==0", "ip.src", "ip.dst", "tcp.dstport")
    synack = fields("tcp.flags.syn==1 && tcp.flags.ack==1", "ip.src", "tcp.srcport")
    attacker = Counter((s, d, p) for s, d, p in syn).most_common(1)[0][0][0]
    victim_ip, victim_port = Counter((s, p) for s, p in synack).most_common(1)[0][0]

    # --- Q5: số request/connection, UA, referer -----------------------------
    # chỉ tính request phát ra TỪ máy tấn công (bỏ nhiễu của chính nạn nhân)
    reqs = [r for r in fields("http.request", "ip.src", "http.request.uri", "http.user_agent", "http.referer")
            if r and r[0] == attacker]
    methods = Counter(r[1] for r in reqs)
    uas = Counter(r[2] for r in reqs if len(r) > 2 and r[2])
    refs = Counter(r[3] for r in reqs if len(r) > 3 and r[3])
    flag_hits = sorted({m.group(0) for r in reqs for m in [re.search(r"[A-Za-z0-9_]*CTF\{[^}]*\}", r[3] if len(r) > 3 else "")] if m})

    # --- Q7: khung thời gian -------------------------------------------------
    t = tshark("-T", "fields", "-e", "frame.time_relative")
    duration = float(t[-1]) if t else 0.0

    print("\n[ĐÁP ÁN TỰ ĐỘNG RÚT RA]")
    print(f"  Q1 attacking machine IP : {attacker}")
    print(f"  Q2 victim IP            : {victim_ip}")
    print(f"  Q3 victim port          : {victim_port}")
    print(f"  Q4 kiểu tấn công        : HTTP flood (L7 DoS) — 1 nguồn, User-Agent xoay vòng (chữ ký UFONet)")
    print(f"  Q5 số kết nối SYN       : {len(syn)}  | số request HTTP: {len(reqs)}")
    print(f"  Q6 UA / tool            : {uas.most_common(3)}")
    print(f"  Q7 cửa sổ thời gian     : {duration:.2f}s ({t[0]} → {t[-1]} giây tương đối)")
    print(f"  Q8 flag ẩn trong header : {flag_hits or 'không thấy'}")
    print(f"     referer dùng nhiều    : {refs.most_common(2)}")
    print(f"\n  => ỨNG VIÊN FLAG (chưa chấm được): CTF{{{attacker}}}  |  battleCTF{{{attacker}}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
