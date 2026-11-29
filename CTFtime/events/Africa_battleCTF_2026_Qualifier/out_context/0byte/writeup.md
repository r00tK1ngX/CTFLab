---
title: "0byte"
ctf_event: "Africa_battleCTF_2026_Qualifier"
category: "out context"
difficulty: "Hard"
points: 50
date: "2026-10-05"
operator: "r00tK1ngX"
flag: ""
tags: [out_context, pcap, hidden-channel, legacy]
---

# 🚩 [WRITEUP] 0byte (OUT CONTEXT) — 50 pts 🟡 CHƯA GIẢI QUYẾT

> Trung thực: **chưa ra flag**. Ghi lại toàn bộ dấu vết để lần sau/agent khác tiếp tục, kèm danh sách ứng viên đã bị loại.

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
- **Đề bài**: description duy nhất `Format : battleCTF{....}`; không attachment, không connection, không hint
  (`max_attempts: 0` ⇒ không giới hạn lượt, `solves: 54`).
- **Cái đang có**: artifact duy nhất của cả category "out context" là pcap của BH1 (`CTF1.pcapng`).
- **Giả thuyết chính**: kênh ẩn **0-byte payload** (exfil trong header / request rỗng) → tên bài = "0byte".
  Trong pcap tồn tại đúng 1 chuỗi flag-like trong `Referer`:
  `http://ctf.local/CTF{UF0N3t_DD0S_4n4lys1s_2026}`.

## 02. TRINH SÁT & MỔ XẺ (RECON & ROOT CAUSE ANALYSIS)
### A. Vì sao nghi pcap?
Cùng category với `Operation BLACKHOLE 1..5` (dùng chung 1 pcap); `0byte` không có artifact riêng ⇒ người ra đề
đặt bài này **trên cùng dữ liệu**.

### B. Các lớp đã kiểm tra (đều âm tính)
```bash
# 1) mọi chuỗi flag-like trong pcap
strings -n 4 src/CTF1.pcapng | grep -oE "[A-Za-z0-9_]*CTF\{[^}]*\}" | sort | uniq -c
#      50 CTF{UF0N3t_DD0S_4n4lys1s_2026}

# 2) payload 0 byte / request rỗng? (667×3114B + 1×460B)
tshark -r src/CTF1.pcapng -Y http.response -T fields -e http.content_length | sort | uniq -c

# 3) covert channel ở header: ip.id / TCP timestamp / window size trên 50 request curl
tshark -r src/CTF1.pcapng -Y 'http.request.uri contains "debug" && ip.src==192.168.43.128' \
       -T fields -e http.request.uri -e ip.id -e tcp.srcport -e tcp.window_size_value -e tcp.options.timestamp.tsval
# -> ip.id ngẫu nhiên, tsval không mang ASCII, window_size cố định 63 => không có kênh ẩn

# 4) kích thước body / object HTTP
tshark -r src/CTF1.pcapng --export-objects http,http_objects -q && md5sum http_objects/* | awk '{print $1}' | sort | uniq -c
#    667  398ae7dba19ff7a51fadfe0f9ec10fc1   (dir listing, giống hệt nhau)
#      1  32c4d6c9c4b197c21d7c676b45635ef8   (404 /fichier-inexistant)
```

### C. Bối cảnh legacy (quan trọng cho hướng đi tiếp)
- Event 2024 của **cùng organizer** (`0xbugpwn`) có challenge tên **`0byte`** ở category **Reverse**
  (`0byte.zip`, AES-encrypted, chứa `0byte.exe`) — xem repo `0xbugpwn/AfricabattleCTF2024`.
- ⇒ "0byte" 2026 nằm trong category **`out context`** = bài legacy/warm-up, **rất có thể là re-run** của bài 2024
  — và attachment 2026 **không tồn tại** (đúng nghĩa "0 byte": attachment rỗng/mất).
- Cùng category còn có `Discord` (2023/2024 cũng có) → category này rõ ràng là "tái sử dụng legacy".

## 03. ĐÃ THỬ & BỊ TỪ CHỐI (unlimited attempts, có log)
| Submission | Kết quả |
| :--- | :--- |
| `battleCTF{UF0N3t_DD0S_4n4lys1s_2026}` | ❌ incorrect |
| `CTF{UF0N3t_DD0S_4n4lys1s_2026}` | ❌ incorrect |
| `battleCTF{0byte}`, `CTF{0byte}`, `battleCTF{....}` | ❌ incorrect |
| `battleCTF{192.168.43.128}`, `CTF{192.168.43.128}` | ❌ incorrect |

## 04. TƯ DUY NGƯỜI RA ĐỀ (AUTHOR MINDSET)
- 🎯 50 điểm + mô tả trơ trọi + không artifact = **"đố theo kiểu cực đoan"**: hoặc bạn *đã thấy* dữ liệu (kênh ẩn trong pcap),
  hoặc bạn *đã đọc* thông tin ở kênh ngoài (Discord/organizer site).
- 🕳️ **Bẫy**: chuỗi flag trong `Referer` là mồi rất bắt mắt (dễ khiến submit sai); format ghi trong description
  (`battleCTF{....}`) **trái** với format platform công bố (`CTF{...}`) → dễ lãng phí lượt nếu vội.
- ⚡ **Đối chiếu độ khó**: 54 solves / 50 pts ⇒ phần lớn người giải được **không** dựa vào pcap (nếu dựa vào pcap thì
  số solves sẽ tương đương BH1 = 103). Đây là bằng chứng mạnh cho giả thuyết **nguồn thông tin nằm NGOÀI platform**
  (Discord → flag-format example / hint).

## 05. FLAG
```text
# CHƯA CÓ
```

## 06. HƯỚNG GIẢI QUYẾT TIẾP (NEXT STEPS)
1. Vào **Discord BUG|PWN** (kênh `#announcements` / `#rules`) — tiền lệ 2023 `battleCTF{WeLoveAfrica}`, 2024 `battleCTF{HereWeGo}`.
2. Tải `0byte.zip` (2024) và crack/unpack để lấy flag legacy nếu 2026 là re-run.
3. Nếu vẫn bế tắc: report cho organizer nghi vấn "attachment bị lỗi 0 byte" (đúng rule: bug platform → report riêng).
