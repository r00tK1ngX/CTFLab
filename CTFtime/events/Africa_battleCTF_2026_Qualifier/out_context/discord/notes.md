# 📝 RECON NOTES: discord (OUT CONTEXT) — 4 pts 🔒 BLOCKED

- **Target URL / Host:** Discord server của BUG|PWN (battleCTF) — link invite **không** được công bố trên platform
  (challenge description RỖNG, không có file, không `connection_info`; nav/trang `/rules` render bằng JS, không lộ invite)
- **Port / Service:** Discord (HTTPS/WSS)
- **Credentials / Leaks:** ❌ agent **không có** tài khoản Discord ⇒ không đọc được message trong server
- **Initial Clues:**
  - Challenge có `solves: 90` (nhiều nhất giải) + 4 pts ⇒ **dễ**, nghĩa là flag nằm ở chỗ ai cũng thấy sau khi join Discord
  - Tiền lệ cùng organizer:
    - 2023 (`Africa battleCTF 2023 prequal`, Misc 50): flag nằm trong `#announcements` — `battleCTF{WeLoveAfrica}`
    - 2024 (`battleCTF 2024`, Misc/`Rules`): flag nằm trong `#announcements` — `battleCTF{HereWeGo}`

## ❌ Ứng viên đã thử (max_attempts: 0 ⇒ không mất lượt)
| Submission | Kết quả |
| :--- | :--- |
| `CTF{WeLoveAfrica}` | ❌ incorrect |
| `battleCTF{WeLoveAfrica}` | ❌ incorrect |
| `CTF{HereWeGo}` | ❌ incorrect |

⇒ Flag 2026 là **chuỗi mới** nằm trong server Discord 2026 (nhiều khả năng ở `#announcements`/`#rules` dưới dạng
"flag format example"). Không thể lấy bằng suy luận/OSINT công khai.

## ✅ Việc cần làm (cần operator)
1. Join Discord BUG|PWN (link thường có trong announcement của organizer/CTFtime event page/`bugpwn.com`), đọc
   `#announcements`, `#rules`, `#battlectf-2026`.
2. Submit `CTF{<chuỗi thấy được>}` (theo format platform) hoặc `battleCTF{<chuỗi>}` (nếu server ghi format cũ — challenge này
   **không giới hạn lượt** nên thử cả hai không tốn gì).
3. Ghi lại chuỗi vào `flag.txt` rồi chạy `../../sync-flags.sh` để đồng bộ.
