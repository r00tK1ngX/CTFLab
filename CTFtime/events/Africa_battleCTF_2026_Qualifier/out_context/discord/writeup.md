---
title: "discord"
ctf_event: "Africa_battleCTF_2026_Qualifier"
category: "out context"
difficulty: "Easy"
points: 4
date: "2026-10-05"
operator: "r00tK1ngX"
flag: ""
tags: [out_context, osint, community]
---

# 🚩 [WRITEUP] discord (OUT CONTEXT) — 4 pts 🔒 BLOCKED (thiếu quyền truy cập Discord)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
- **Đề bài**: chỉ có tên `Discord`, **description rỗng**, không attachment, không connection info, 4 pts, **90 solves**.
- **Bản chất**: bài "cộng đồng" — flag nằm trong **Discord server của BUG|PWN**, không nằm trên platform.
  Đây là mô-típ **lặp lại qua nhiều mùa** của organizer:
  - 2023 — Misc `Discord` (50 pts): flag ở `#announcements` → `battleCTF{WeLoveAfrica}`
  - 2024 — Misc `Rules`: flag ở `#announcements` → `battleCTF{HereWeGo}`
  - 2026 — `out context/Discord` (4 pts): chuỗi mới, phải join server mới đọc được
- **Trạng thái**: 🔒 **BLOCKED** — agent không có tài khoản Discord; invite link không xuất hiện ở bất kỳ trang nào
  truy cập được (platform nav, `/rules`, `bugpwn.com`, repo organizer, ctftime).

## 02. TRINH SÁT (RECON)
```bash
# 1) platform: challenge có rỗng description?
curl -s -H "Cookie: <sess>" https://ctf.bugpwn.com/api/v1/challenges/10 | jq '.data.description, .data.files, .data.connection_info'
# -> "", [], null

# 2) tìm invite link ở mọi nguồn công khai
curl -s https://ctf.bugpwn.com/rules | grep -oiE "discord[a-z./]{0,3}\.gg/[A-Za-z0-9]+"
curl -sL https://bugpwn.com/ | grep -oi "discord[^\"< ]*"
# -> không có (site bugpwn.com render bằng JS, không lộ invite trong HTML)

# 3) thử flag theo tiền lệ (challenge KHÔNG giới hạn lượt)
#    CTF{WeLoveAfrica} ❌ | battleCTF{WeLoveAfrica} ❌ | CTF{HereWeGo} ❌
```

## 03. TƯ DUY NGƯỜI RA ĐỀ (AUTHOR MINDSET)
- 🎯 **Ý đồ**: tạo "cửa vào cộng đồng" rẻ điểm — phần thưởng 4 pts cho ai chịu join Discord.
  Nhưng nó cũng đóng vai trò **kênh phát thông tin chính thức** (announcement + flag-format example) cho các bài khác.
- 🕳️ **Bẫy/Ràng buộc**: description rỗng ⇒ người chơi phải tự tìm invite (organizer cố tình bắt "chịu khó theo dõi kênh chính thức").
- ⚡ **Đối chiếu**: 90 solves (nhiều nhất) trong khi BH1 chỉ 103 — với 4 pts thì đây gần như "free points" cho người chơi có mặt trong Discord.

## 04. FLAG
```text
# CHƯA CÓ — cần operator join Discord BUG|PWN và đọc #announcements / #rules
```

## 05. VIỆC CẦN LÀM (NEXT STEPS)
1. Join Discord BUG|PWN (invite thường được organizer đăng ở CTFtime event page / social của `0xbugpwn`).
2. Đọc `#announcements`, `#rules`, `#battlectf` — tìm dòng "flag format example" hoặc flag được pin.
3. Submit cả hai biến thể nếu cần (`CTF{...}` theo /rules, `battleCTF{...}` theo tiền lệ) — **không giới hạn lượt**, không rủi ro.
4. Lưu vào `flag.txt`, chạy `../../sync-flags.sh`.
