# 📝 RECON NOTES: 0byte (OUT CONTEXT) — 50 pts

- **Target URL / Host:** ❌ KHÔNG CÓ — challenge "trần": không attachment, không `connection_info`, mô tả chỉ 1 dòng
- **Port / Service:** —
- **Credentials / Leaks:** —
- **Initial Clues:**
  ```
  Format : battleCTF{....}
  ```
  (description duy nhất — `max_attempts: 0` ⇒ **không giới hạn lượt**, thoải mái thử nghiệm)

## 🧠 Suy luận & giả thuyết
1. **Artifact duy nhất của category "out context" là `CTF1.pcapng`** (đính kèm ở BH1). 0byte nhiều khả năng là bài
   *"tìm hidden channel trong pcap"* — tên bài "0byte" gợi ý **payload 0 byte** (GET không body) / header.
2. Trong pcap có **đúng 1 chuỗi flag-like**: `Referer: http://ctf.local/CTF{UF0N3t_DD0S_4n4lys1s_2026}` (66 request).
3. 2024 BUG|PWN từng có challenge tên **`0byte`** (category Reverse, `0byte.zip` AES-encrypted, `0byte.exe`)
   → xem `https://github.com/0xbugpwn/AfricabattleCTF2024/tree/main/Qualifier/Reverse/0byte`.
   Khả năng cao đây là **bản re-run legacy** (giải thích "out context") nhưng ATTACHMENT ĐÃ BIẾN MẤT (0 byte!).
4. Đã kiểm tra covert channel cổ điển trên pcap: `ip.id` (ngẫu nhiên), `tcp.options.timestamp.tsval` (không mang ASCII),
   độ dài payload (667×3114 B + 1×460 B), User-Agent (chỉ để giả UA) ⇒ **không** có kênh ẩn dạng header.

## ❌ Các ứng viên ĐÃ SUBMIT và bị từ chối (unlimited attempts — có bằng chứng)
| # | Submission | Kết quả |
| :-- | :--- | :--- |
| 1 | `battleCTF{UF0N3t_DD0S_4n4lys1s_2026}` | `{"status":"incorrect"}` |
| 2 | `CTF{UF0N3t_DD0S_4n4lys1s_2026}` | `{"status":"incorrect"}` |
| 3 | `battleCTF{0byte}` / `CTF{0byte}` / `battleCTF{....}` | `{"status":"incorrect"}` ×3 |
| 4 | `battleCTF{192.168.43.128}` / `CTF{192.168.43.128}` | `{"status":"incorrect"}` ×2 |

⇒ Nội dung flag **không phải** token Referer, không phải tên bài, không phải IP attacker.

## 🎯 Hướng còn lại (chưa làm)
1. **Discord của BUG|PWN**: nhiều challenge legacy (`Discord`, `0byte`) có hint/flag-format example nằm trong server
   (tiền lệ 2023: `battleCTF{WeLoveAfrica}`, 2024: `battleCTF{HereWeGo}` nằm ở `#announcements`).
   → **Cần account Discord của operator** (agent không có credential).
2. **Mở lại bài `0byte` mùa 2024**: có `0byte.zip` (AES-encrypted, cần password) trong repo organizer
   `0xbugpwn/AfricabattleCTF2024` — nếu 2026 là re-run thì flag có thể lấy từ writeup 2024 (chưa tìm được writeup public).
3. Hỏi organizer qua kênh chính thức nếu nghi ngờ **attachment upload lỗi** (0 byte thật) — đây là bug vận hành, được phép report.
