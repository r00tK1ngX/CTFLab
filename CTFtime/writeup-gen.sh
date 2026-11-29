#!/usr/bin/env bash
# ==============================================================================
# CYBERPUNK CTF WRITEUP GENERATOR (DEEP INTEL & AUTHOR MINDSET ENGINE)
# Operator: r00tK1ngX
# Encapsulated Challenge Architecture: stores writeup.md directly inside challenge dir
# ==============================================================================

set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CURRENT_DIR="$(pwd)"

ARG1="$1"
ARG2="$2"

# Phát hiện ngữ cảnh thực thi:
if [ -n "$ARG1" ] && [ -n "$ARG2" ]; then
    # Được gọi với 2 tham số: ./writeup-gen.sh <CATEGORY> <CHALL_NAME> hoặc <CHALL_NAME> <CATEGORY>
    # Kiểm tra xem tham số nào là category
    CATEGORIES="web|pwn|crypto|reverse|forensics|misc|ai_ml|osint"
    if [[ "$ARG1" =~ ^($CATEGORIES)$ ]]; then
        CATEGORY="$ARG1"
        CHALL_NAME="$ARG2"
    elif [[ "$ARG2" =~ ^($CATEGORIES)$ ]]; then
        CATEGORY="$ARG2"
        CHALL_NAME="$ARG1"
    else
        CATEGORY="$ARG1"
        CHALL_NAME="$ARG2"
    fi

    if [ -d "$CURRENT_DIR/$CATEGORY/$CHALL_NAME" ]; then
        TARGET_DIR="$CURRENT_DIR/$CATEGORY/$CHALL_NAME"
    elif [ -d "$CURRENT_DIR/$CHALL_NAME" ]; then
        TARGET_DIR="$CURRENT_DIR/$CHALL_NAME"
    else
        TARGET_DIR="$CURRENT_DIR/$CATEGORY/$CHALL_NAME"
        mkdir -p "$TARGET_DIR"
    fi
elif [ -z "$ARG1" ]; then
    # Được gọi không có tham số: kiểm tra xem có đang ở trong thư mục challenge hay không
    # Cấu trúc: events/<EVENT_NAME>/<CATEGORY>/<CHALL_NAME>
    CHALL_NAME="$(basename "$CURRENT_DIR")"
    CATEGORY="$(basename "$(dirname "$CURRENT_DIR")")"
    TARGET_DIR="$CURRENT_DIR"
else
    echo -e "\033[1;31m[CRIT_FAIL] Thiếu thông tin tạo Writeup!\033[0m"
    echo -e "\033[1;36mCú pháp:\033[0m ./writeup-gen.sh <CATEGORY> <TÊN_CHALLENGE>"
    echo -e "         Hoặc chạy trực tiếp \`writeup-gen.sh\` bên trong thư mục bài thi."
    echo -e "\033[1;33mCategory hợp lệ:\033[0m web | pwn | crypto | reverse | forensics | misc | ai_ml | osint"
    echo -e "\033[1;35mVí dụ:\033[0m   ./writeup-gen.sh web baby_sqli"
    exit 1
fi

TARGET_FILE="$TARGET_DIR/writeup.md"
FLAG_FILE="$TARGET_DIR/flag.txt"

# Đảm bảo flag.txt tồn tại bên cạnh writeup.md
[ -f "$FLAG_FILE" ] || touch "$FLAG_FILE"

if [ -f "$TARGET_FILE" ]; then
    echo -e "\033[1;33m[CAUTION] File writeup đã tồn tại: $TARGET_FILE\033[0m"
    exit 0
fi

# Đọc flag nếu đã có trong flag.txt
CURRENT_FLAG=$(cat "$FLAG_FILE" 2>/dev/null || echo "")
[ -z "$CURRENT_FLAG" ] && CURRENT_FLAG="flag{...}"

EVENT_NAME="$(basename "$(dirname "$(dirname "$TARGET_DIR")")" 2>/dev/null || echo "CTF_EVENT")"

cat << EOF > "$TARGET_FILE"
---
title: "${CHALL_NAME}"
ctf_event: "${EVENT_NAME}"
category: "${CATEGORY}"
difficulty: "Easy / Medium / Hard"
points: 0
date: "$(date '+%Y-%m-%d')"
operator: "r00tK1ngX"
flag: "${CURRENT_FLAG}"
tags: [${CATEGORY}]
---

# 🚩 [WRITEUP] ${CHALL_NAME} (${CATEGORY^^})

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Lỗ hổng cốt lõi của bài thi là gì? (Ví dụ: Format String dẫn tới Overwrite GOT table, hay JWT Weak HMAC secret crack được bằng hashcat).
- **Mục tiêu**: Lấy flag nằm tại \`/flag.txt\` hoặc đọc từ database/response.
- **Lỗ hổng chính**: \`...\`

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (File & Checksec / Endpoint Scan)
\`\`\`bash
# Kiểm tra định dạng và cơ chế bảo vệ
file ./src/*
checksec --file=./src/* 2>/dev/null || true
\`\`\`

### B. Mổ Xẻ Điểm Gãy Mã Nguồn / Logic
- Chỉ ra đoạn code hoặc hàm gây ra lỗi (kèm trích dẫn dòng code):
\`\`\`text
// Đoạn mã nguồn có lỗ hổng
...
\`\`\`
- **Cơ chế lỗi**: Giải thích vì sao đoạn code trên lại bị khai thác được khi kẻ tấn công truyền payload đặc biệt.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu người ra đề nghĩ gì khi thiết kế bài toán này.*

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Tác giả muốn người chơi phải học/nắm được kỹ thuật gì?
  - Tại sao tác giả lại áp dụng các filter/sandbox/seccomp này? (Ràng buộc người chơi không được dùng cách tầm thường).

- 🕳️ **Bẫy tâm lý & Rabbit Holes (Tác giả đã gài bẫy ta ở đâu?)**:
  - Những manh mối giả (Decoy strings, hàm ẩn không dùng tới) mà tác giả cố tình để lại khiến ta mất thời gian.
  - Sự khác biệt giữa suy đoán ban đầu và thực tế bản chất đề thi.

- ⚡ **Intended Solve vs Unintended Solve**:
  - Bài này được giải theo đúng ý đồ tác giả hay tìm ra lỗi logic ngoài dự kiến?

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Phân tích điểm chèn dữ liệu / leak địa chỉ...
2. **Bước 2**: Xây dựng payload kiểm soát luồng thực thi / bypass filter...
3. **Bước 3**: Kích hoạt payload và giải mã Flag.

### 💻 PoC / Exploit Script Hoàn Chỉnh
\`\`\`python
# Xem chi tiết tại ./solve.py hoặc ./exploit.py
\`\`\`

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
\`\`\`text
$(cat "$FLAG_FILE" 2>/dev/null || echo "CSS{...}")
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

echo -e "\033[1;32m[SEC_OK] File Writeup phân tích sâu đã tạo thành công:\033[0m"
echo -e "\033[1;37m$TARGET_FILE\033[0m"
