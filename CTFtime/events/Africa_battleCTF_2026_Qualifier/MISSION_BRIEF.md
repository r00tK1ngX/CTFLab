# 🎯 MISSION BRIEFING: Africa_battleCTF_2026_Qualifier

- **Platform / CTFd URL:** https://ctf.bugpwn.com/
- **CTFtime event:** https://ctftime.org/event/3462 — *Africa battleCTF 2026 Qualifier* (BUG|PWN)
- **Cửa sổ giải:** 2026-10-04 23:00 UTC → 2026-11-04 23:00 UTC (31 ngày, rolling release)
- **Operator:** `r00tK1ngX` (user id 290) | **Team:** `DTU_CTF` (individual participation — luật cấm multi-account)
- **Flag format (theo trang /rules):** `CTF{...}` — "Submit exactly what the challenge gives you, nothing added or stripped."
- **Tổng bộ điểm của giải (theo scoreboard):** 124 pts / 8 challenges

## 📊 Scoreboard & Progress
- Current Points: **30** (1/8 solved)
- Top scoreboard hiện tại: 124 pts (top 15 đều 124 pts) — tổng 128 người chơi có điểm
- Place của account: ~95

## 🗺️ Bản đồ challenge (toàn bộ set hiện có)
| # | Challenge | Category | Pts | Solves | Trạng thái |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 11 | TicketVault | web | 30 | 40 | ✅ SOLVED |
| 10 | Discord | out context | 4 | 90 | 🔒 cần account Discord của server BUG\|PWN |
| 1 | Operation BLACKHOLE 1 | out context | 5 | 103 | ⛔ LOCKED (0 tries remaining) |
| 9 | 0byte | out context | 50 | 54 | 🟡 chưa ra (challenge “trần”, không file/không connection) |
| 2 | Operation BLACKHOLE 2 | out context | 5 | (ẩn) | 🚪 hidden — chỉ mở sau khi giải BH1 |
| 3 | Operation BLACKHOLE 3 | out context | 10 | (ẩn) | 🚪 hidden |
| 4 | Operation BLACKHOLE 4 | out context | 10 | (ẩn) | 🚪 hidden |
| 5 | Operation BLACKHOLE 5 | out context | 10 | (ẩn) | 🚪 hidden |

Set "out context" = 4 + 50 + 5 + 5 + 10 + 10 + 10 = **94 pts**; cộng TicketVault (30) = 124 pts.

## 🚩 Flag Vault (Encapsulated Challenge Summary)
| Challenge | Category | Points | Flag Path | Solved At |
| :--- | :--- | :--- | :--- | :--- |
| TicketVault | web | 30 | `web/ticketvault/flag.txt` | 2026-10-05 (đã submit, `solved_by_me: true`) |
| Operation BLACKHOLE 1 | out context | 5 | `out_context/operation_blackhole_1/` (chưa có) | ⛔ attempts exhausted |
| 0byte | out context | 50 | `out_context/0byte/` (chưa có) | 🟡 open |
| Discord | out context | 4 | `out_context/discord/` (chưa có) | 🔒 cần Discord |

## 🧨 Bài học vận hành (đọc trước khi submit!)
1. **CTFd ở platform này tiêu thụ 1 lượt "chết":** BH1 có `max_attempts: 2` nhưng lượt submit thứ 2 (dù đúng hay sai) đã bị trả về
   `{"status":"ratelimited","message":"Not accepted. You have 0 tries remaining"}` → **số lượt được CHẤM thực tế = max_attempts − 1**.
   ⇒ Với challenge có giới hạn lượt: **TUYỆT ĐỐI không submit để "thử format"**. Phải chốt đáp án 100% rồi mới bấm.
2. `Discord` (10) và `0byte` (9) có `max_attempts: 0` = **không giới hạn lượt** → tha hồ thử nghiệm có kiểm chứng.
3. Flag format của giải **không đồng nhất**: TicketVault nhận `CTF{...}` (đúng như trang /rules) nhưng mô tả `0byte` lại ghi
   `Format : battleCTF{....}` (format cũ của các mùa 2023/2024). Cả hai biến thể đã được test trên challenge không giới hạn lượt → **chỉ có nội dung bên trong ngoặc là quyết định**.
4. Đừng tin writeup public mới đăng trong lúc giải đang mở: repo `ivbochkov2011-commits/battleCTF-2026-Writeups` (đẩy lên 2026-10-05) là văn bản do LLM sinh, có chi tiết bịa (báo "qualifier đã kết thúc", "expired"). Đã đối chiếu → **sai**, không dùng làm nguồn.

## 📝 Operator Notes
- Challenge dirs tạo bằng `./chall-init.sh <category> <tên_bài>`; writeup bằng `./writeup-gen.sh` (chạy trong thư mục bài).
- Category `out_context` được tạo riêng để mirror taxonomy của platform ("out context" — các bài legacy/warm-up nằm ngoài 4 category chính pwn/web/OT/vuln-research).
- `_raw/` chứa JSON gốc của CTFd API (challenge detail) làm bằng chứng.
