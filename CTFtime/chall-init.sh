#!/usr/bin/env bash
# ==============================================================================
# CYBERPUNK CTF CHALLENGE INITIALIZER
# Operator: r00tK1ngX
# Encapsulated Challenge Architecture (flag.txt + writeup.md per challenge)
# ==============================================================================

set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CURRENT_DIR="$(pwd)"

CATEGORY="$1"
CHALL_NAME="$2"

if [ -z "$CATEGORY" ] || [ -z "$CHALL_NAME" ]; then
    echo -e "\033[1;31m[CRIT_FAIL] Thiếu thông tin tạo Challenge!\033[0m"
    echo -e "\033[1;36mCú pháp:\033[0m ./chall-init.sh <CATEGORY> <TÊN_CHALLENGE>"
    echo -e "\033[1;33mCategory:\033[0m web | pwn | crypto | reverse | forensics | misc | ai_ml | osint"
    echo -e "\033[1;35mVí dụ:\033[0m   ./chall-init.sh web baby_sqli"
    echo -e "         ./chall-init.sh crypto rsa_revenge"
    exit 1
fi

# Chuẩn hóa tên category (chuyển chữ thường)
CATEGORY=$(echo "$CATEGORY" | tr '[:upper:]' '[:lower:]')

# Xác định thư mục đích
if [ -d "$CURRENT_DIR/$CATEGORY" ]; then
    # Đang chạy từ trong thư mục event (events/<EVENT_NAME>)
    TARGET_DIR="$CURRENT_DIR/$CATEGORY/$CHALL_NAME"
    EVENT_NAME="$(basename "$CURRENT_DIR")"
elif [ -d "$CURRENT_DIR/events" ]; then
    # Đang chạy từ root (~/CTFLab/CTFtime) nhưng chưa chỉ định event
    echo -e "\033[1;31m[CAUTION] Vui lòng chuyển vào thư mục giải đấu trước khi tạo challenge:\033[0m"
    echo -e "cd events/<TÊN_GIẢI_ĐẤU> && ./chall-init.sh $CATEGORY $CHALL_NAME"
    exit 1
else
    # Đang ở category hoặc nơi khác
    TARGET_DIR="$CURRENT_DIR/$CHALL_NAME"
    EVENT_NAME="CTF_EVENT"
fi

if [ -d "$TARGET_DIR" ]; then
    echo -e "\033[1;33m[CAUTION] Challenge '$CHALL_NAME' đã tồn tại: $TARGET_DIR\033[0m"
    exit 0
fi

echo -e "\033[1;36m[░▒▓█ ⚡ KHỞI TẠO CHALLENGE: [$CATEGORY] $CHALL_NAME █▓▒░]\033[0m"

# 1. Tạo thư mục bài thi và thư mục chứa source/artifacts
mkdir -p "$TARGET_DIR/src"

# 2. Tạo flag.txt rỗng sẵn sàng đón cờ
touch "$TARGET_DIR/flag.txt"

# 3. Tạo notes.md để ghi chép trinh sát ban đầu
cat << EOF > "$TARGET_DIR/notes.md"
# 📝 RECON NOTES: ${CHALL_NAME} (${CATEGORY^^})
- **Target URL / Host:** 
- **Port / Service:** 
- **Credentials / Leaks:** 
- **Initial Clues:** 
EOF

# 4. Sinh file solve/exploit phù hợp theo từng Category
case "$CATEGORY" in
    pwn)
        cat << 'EOF' > "$TARGET_DIR/exploit.py"
#!/usr/bin/env python3
from pwn import *

context.terminal = ['tmux', 'splitw', '-h']
exe = context.binary = ELF('./src/chall', checksec=False) if os.path.exists('./src/chall') else None
context.log_level = 'debug'

def start(argv=[], *a, **kw):
    if args.REMOTE:
        return remote(sys.argv[1], int(sys.argv[2]))
    if args.GDB:
        return gdb.debug([exe.path] + argv, gdbscript=gdbscript, *a, **kw)
    return process([exe.path] + argv, *a, **kw)

gdbscript = '''
init-gef
continue
'''.strip()

io = start()

# Payload construction...

io.interactive()
EOF
        chmod +x "$TARGET_DIR/exploit.py"
        ;;
    web)
        cat << 'EOF' > "$TARGET_DIR/solve.py"
#!/usr/bin/env python3
import requests
import re
import sys

TARGET_URL = "http://target.ctf.local:8080"
s = requests.Session()
s.headers.update({
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"
})

def solve():
    print(f"[*] Targeting: {TARGET_URL}")
    r = s.get(f"{TARGET_URL}/")
    print(f"[+] Status: {r.status_code}")
    # Payload injection & flag retrieval...

if __name__ == "__main__":
    solve()
EOF
        chmod +x "$TARGET_DIR/solve.py"
        ;;
    crypto)
        cat << 'EOF' > "$TARGET_DIR/solve.py"
#!/usr/bin/env python3
from Crypto.Util.number import long_to_bytes, bytes_to_long, inverse, isPrime
import math

def solve():
    print("[*] Initializing cryptanalysis...")
    # Math / Decryption logic...

if __name__ == "__main__":
    solve()
EOF
        chmod +x "$TARGET_DIR/solve.py"
        ;;
    reverse)
        cat << 'EOF' > "$TARGET_DIR/solve.py"
#!/usr/bin/env python3
import sys

def solve():
    print("[*] Reversing algorithm & key generation...")
    # Decoding / Keygen / Z3 logic...

if __name__ == "__main__":
    solve()
EOF
        chmod +x "$TARGET_DIR/solve.py"
        ;;
    *)
        cat << 'EOF' > "$TARGET_DIR/solve.py"
#!/usr/bin/env python3
import sys

def solve():
    print("[*] Running solution script...")

if __name__ == "__main__":
    solve()
EOF
        chmod +x "$TARGET_DIR/solve.py"
        ;;
esac

# 5. Sinh template writeup.md chuẩn author mindset ngay trong thư mục bài thi
cat << EOF > "$TARGET_DIR/writeup.md"
---
title: "${CHALL_NAME}"
ctf_event: "${EVENT_NAME}"
category: "${CATEGORY}"
difficulty: "Easy / Medium / Hard"
points: 0
date: "$(date '+%Y-%m-%d')"
operator: "r00tK1ngX"
flag: "CSS{...}"
tags: [${CATEGORY}]
---

# 🚩 [WRITEUP] ${CHALL_NAME} (${CATEGORY^^})

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Lỗ hổng cốt lõi của bài thi là gì? (Ví dụ: Format String dẫn tới Overwrite GOT table, hay JWT Weak HMAC secret crack được bằng hashcat).
- **Mục tiêu**: Lấy flag nằm tại \`/flag.txt\` hoặc đọc từ response / database.
- **Lỗ hổng chính**: \`...\`

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (File & Checksec / HTTP Probing)
\`\`\`bash
# Kiểm tra thuộc tính đề bài
file ./src/*
\`\`\`

### B. Mổ Xẻ Điểm Gãy Mã Nguồn / Logic
- Đoạn mã nguồn hoặc logic có lỗ hổng:
\`\`\`text
...
\`\`\`
- **Cơ chế lỗi**: Giải thích vì sao đoạn code trên lại bị khai thác được khi truyền payload đặc biệt.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu người ra đề nghĩ gì khi thiết kế bài toán này.*

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Tác giả muốn người chơi phải học/nắm được kỹ thuật gì?
  - Tại sao tác giả lại áp dụng các filter/sandbox/seccomp này?

- 🕳️ **Bẫy tâm lý & Rabbit Holes (Tác giả đã gài bẫy ta ở đâu?)**:
  - Những manh mối giả mà tác giả cố tình để lại khiến ta mất thời gian.

- ⚡ **Intended Solve vs Unintended Solve**:
  - Bài này được giải theo đúng ý đồ tác giả hay tìm ra lỗi logic ngoài dự kiến?

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Phân tích điểm chèn dữ liệu (Injection / Overflow / Math flaw)...
2. **Bước 2**: Xây dựng payload vượt qua các cơ chế kiểm tra...
3. **Bước 3**: Kích hoạt payload và giải mã Flag.

### 💻 PoC / Exploit Script Hoàn Chỉnh
\`\`\`python
# Xem chi tiết tại ./solve.py hoặc ./exploit.py
\`\`\`

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
\`\`\`text
# Flag được lưu trữ trực tiếp tại file flag.txt trong thư mục này
\`\`\`

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật mới học được**: 
- 🛠️ **Công cụ / Script cải tiến**: 
- ⚠️ **Sai lầm & Thời gian lãng phí**: 

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Cách vá lỗi triệt để**: 
- 🔒 **Biện pháp phòng thủ nhiều lớp (Defense-in-Depth)**: 
EOF

echo -e "\033[1;32m[SEC_OK] Challenge đã được đóng gói chuẩn chỉnh tại:\033[0m"
echo -e "\033[1;37m$TARGET_DIR\033[0m"
ls -la "$TARGET_DIR"
