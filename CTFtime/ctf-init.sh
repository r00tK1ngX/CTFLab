#!/usr/bin/env bash
# ==============================================================================
# CYBERPUNK CTF WORKSPACE INITIALIZER (CTFTIME PROTOCOL)
# Operator: r00tK1ngX
# Standard: Encapsulated Challenge Architecture (flag.txt + writeup.md per challenge)
# ==============================================================================

set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EVENT_NAME="$1"
PLATFORM_URL="$2"

if [ -z "$EVENT_NAME" ]; then
    echo -e "\033[1;31m[CRIT_FAIL] Thiếu tên giải đấu!\033[0m"
    echo -e "\033[1;36mCú pháp:\033[0m ./ctf-init.sh <EVENT_NAME> [PLATFORM_URL]"
    echo -e "\033[1;33mVí dụ:\033[0m   ./ctf-init.sh CSS_CTF_2026 https://ctf.cybersecurity.sydney/"
    exit 1
fi

TARGET_DIR="$BASE_DIR/events/$EVENT_NAME"

if [ -d "$TARGET_DIR" ]; then
    echo -e "\033[1;33m[CAUTION] Phân vùng sự kiện '$EVENT_NAME' đã tồn tại: $TARGET_DIR\033[0m"
    exit 0
fi

echo -e "\033[1;36m[░▒▓█ ⚡ KHỞI TẠO TỔNG TRẠM TÁC CHIẾN: $EVENT_NAME █▓▒░]\033[0m"

# 1. Tạo các danh mục chuyên đề CTF chuẩn
mkdir -p "$TARGET_DIR"/{web,pwn,crypto,reverse,forensics,misc,ai_ml,osint,notes}

# 2. Tạo symlink công cụ tác chiến tiện ích vào thư mục giải
ln -sf "$BASE_DIR/chall-init.sh" "$TARGET_DIR/chall-init.sh"
ln -sf "$BASE_DIR/writeup-gen.sh" "$TARGET_DIR/writeup-gen.sh"

# 3. Tạo Mission Briefing tracker
cat << EOF > "$TARGET_DIR/MISSION_BRIEF.md"
# 🎯 MISSION BRIEFING: ${EVENT_NAME}

- **Platform / CTFd URL:** ${PLATFORM_URL:-"https://..."}
- **Syndicate Team:** \`DTU_CTF\` | **Operator:** \`r00tK1ngX\`
- **Started At:** $(date '+%Y-%m-%d %H:%M:%S')
- **Flag Format:** \`flag{...}\` / \`CSS{...}\`

## 📊 Scoreboard & Progress
- Current Points: 0
- Solved Challenges: 0

## 🚩 Flag Vault (Encapsulated Challenge Summary)
| Challenge | Category | Points | Flag Path | Solved At |
| :--- | :--- | :--- | :--- | :--- |

## 📝 Operator Notes
- Sử dụng \`./chall-init.sh <category> <tên_bài>\` để khởi tạo bài thi mới.
- Mỗi bài thi được đóng gói riêng biệt với \`flag.txt\`, \`writeup.md\`, \`solve.py\`, \`notes.md\`.
EOF

echo -e "\033[1;32m[SEC_OK] Phân vùng tác chiến đã thiết lập chuẩn hóa tại:\033[0m"
echo -e "\033[1;37m$TARGET_DIR\033[0m"
tree -L 2 "$TARGET_DIR"
