#!/usr/bin/env bash
# ==============================================================================
# CYBERPUNK CTF FLAG SYNC & AGGREGATOR
# Operator: r00tK1ngX
# Aggregates encapsulated flag.txt files across all categories into MISSION_BRIEF
# ==============================================================================

set -e

CURRENT_DIR="$(pwd)"

if [ -f "$CURRENT_DIR/MISSION_BRIEF.md" ]; then
    EVENT_DIR="$CURRENT_DIR"
elif [ -d "$CURRENT_DIR/events" ]; then
    echo -e "\033[1;33m[!] Hãy chuyển vào thư mục sự kiện để quét cờ:\033[0m"
    echo -e "cd events/<TÊN_GIẢI> && ./sync-flags.sh"
    exit 1
else
    EVENT_DIR="$CURRENT_DIR"
fi

echo -e "\033[1;36m[░▒▓█ ⚡ QUÉT TOÀN BỘ FLAG TÁC CHIẾN: $(basename "$EVENT_DIR") █▓▒░]\033[0m"

FOUND=0
echo -e "\033[1;32m══════════════════════════════════════════════════════════════\033[0m"
printf "%-15s | %-25s | %s\n" "CATEGORY" "CHALLENGE" "FLAG STATUS / CONTENT"
echo -e "\033[1;32m══════════════════════════════════════════════════════════════\033[0m"

for flag_file in $(find "$EVENT_DIR" -type f -name "flag.txt" | sort); do
    CHALL_DIR="$(dirname "$flag_file")"
    CHALL_NAME="$(basename "$CHALL_DIR")"
    CATEGORY="$(basename "$(dirname "$CHALL_DIR")")"
    FLAG_CONTENT="$(cat "$flag_file" | tr -d '\r\n')"
    
    if [ -n "$FLAG_CONTENT" ]; then
        printf "\033[1;35m%-15s\033[0m | \033[1;36m%-25s\033[0m | \033[1;32m%s\033[0m\n" "$CATEGORY" "$CHALL_NAME" "$FLAG_CONTENT"
        FOUND=$((FOUND + 1))
    else
        printf "\033[1;35m%-15s\033[0m | \033[1;36m%-25s\033[0m | \033[1;33m[UNSOLVED / EMPTY]\033[0m\n" "$CATEGORY" "$CHALL_NAME"
    fi
done

echo -e "\033[1;32m══════════════════════════════════════════════════════════════\033[0m"
echo -e "\033[1;37mTổng số cờ đã loot thành công:\033[0m \033[1;32m$FOUND\033[0m"
