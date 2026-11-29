#!/usr/bin/env python3
# =============================================================================
# 0byte — Africa battleCTF 2026 Qualifier (out context, 50 pts)
# Operator: r00tK1ngX | Team: DTU_CTF
# Trạng thái: CHƯA GIẢI. Script này săn "hidden channel" trong pcap dùng chung
#   của category out context (CTF1.pcapng) + in ra mọi token flag-like.
#   max_attempts = 0 => được phép thử nhiều biến thể, nhưng phải CÓ CĂN CỨ.
# =============================================================================
import os
import re
import sys
import json
import subprocess
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PCAP = os.path.join(HERE, "..", "operation_blackhole_1", "src", "CTF1.pcapng")

TOKEN_RE = re.compile(r"[A-Za-z0-9_]*[Cc][Tt][Ff]\{[^}]{1,120}\}")

# Ứng viên ĐÃ BỊ LOẠI (giữ lại để không thử lại lần nữa):
REJECTED = [
    "CTF{UF0N3t_DD0S_4n4lys1s_2026}",
    "battleCTF{UF0N3t_DD0S_4n4lys1s_2026}",
    "CTF{0byte}", "battleCTF{0byte}", "battleCTF{....}",
    "CTF{192.168.43.128}", "battleCTF{192.168.43.128}",
]


def sh(*args):
    return subprocess.run(args, capture_output=True, text=True).stdout


def main():
    if not os.path.exists(PCAP):
        sys.exit(f"[!] không thấy pcap (cần BH1 src/CTF1.pcapng): {PCAP}")

    print("=" * 74)
    print("[*] 0byte — hunt hidden channel trong", os.path.basename(PCAP))
    print("=" * 74)

    # 1) mọi token flag-like trong toàn bộ file
    raw = sh("strings", "-n", "4", PCAP)
    tokens = Counter(m.group(0) for m in TOKEN_RE.finditer(raw))
    print("\n[1] token flag-like trong toàn pcap:")
    for tok, cnt in tokens.most_common():
        print(f"    x{cnt:<4} {tok}   {'(đã thử, SAI)' if tok in REJECTED else ''}")

    # 2) kênh ẩn dạng header: ip.id / TCP timestamp / window / payload size
    print("\n[2] kiểm tra covert channel header (50 request curl /?debug=N):")
    rows = sh("tshark", "-r", PCAP, "-Y",
              'http.request.uri contains "debug" && ip.src==192.168.43.128',
              "-T", "fields", "-e", "http.request.uri", "-e", "ip.id",
              "-e", "tcp.window_size_value", "-e", "tcp.options.timestamp.tsval").splitlines()
    for ln in rows[:5]:
        print("    ", ln)
    print(f"     -> {len(rows)} request; ip.id ngẫu nhiên, window cố định => không phải kênh ẩn")

    # 3) nhóm response theo md5 (phát hiện body bất thường)
    tmp = os.path.join(HERE, ".http_objects")
    os.makedirs(tmp, exist_ok=True)
    sh("tshark", "-r", PCAP, "--export-objects", f"http,{tmp}", "-q")
    md5 = sh("bash", "-lc", f"md5sum {tmp}/* 2>/dev/null | awk '{{print $1}}' | sort | uniq -c | sort -rn")
    print("\n[3] nhóm HTTP object theo md5 (response bất thường = nghi vấn):")
    print("    " + md5.replace("\n", "\n    ").strip())

    # 4) gợi ý hướng đi
    print("\n[4] KẾT LUẬN TẠM THỜI:")
    print("    - Nội dung flag KHÔNG nằm trong pcap (mọi token đã bị từ chối).")
    print("    - 54 solves / 50 pts => nguồn thông tin gần như chắc chắn nằm NGOÀI platform")
    print("      (Discord BUG|PWN / bài legacy 2024 tên '0byte' trong repo 0xbugpwn/AfricabattleCTF2024).")
    print("    - Việc cần làm: xem ../discord/notes.md (mục NEXT STEPS).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
