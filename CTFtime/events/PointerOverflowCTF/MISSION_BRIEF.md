# 🎯 MISSION BRIEFING: PointerOverflowCTF

- **Platform URL:** https://pointeroverflowctf.com
- **Active Challenge:** [shape-of-query](https://pointeroverflowctf.com/challenges/shape-of-query/)
- **Operator:** r00tK1ngX_VN (Team: DTU_CTF, Team ID: 326)
- **Time Window:** 2026-09-27 09:00 CDT – 2026-12-06 16:00 CST (Closes 2026-12-07 05:00 ICT)
- **Challenge Release Schedule:** Weekly Waves (Every Sunday @ 21:00 / 22:00 ICT)
- **Flag Format:** `POCTF{...}` / token

---

## 📊 Scoreboard & Progress
- **Current Points:** 822
- **Current Rank:** #8 (Academic Bracket)
- **Total Solves:** 8

---

## 🚩 Flag Vault (Looted Flags)
| Challenge | Category | Points | Flag / Token | Solved At |
| :--- | :--- | :--- | :--- | :--- |
| Where the Light Fails to Fall (ID 99) | OSINT | 400 | `POCTF{99.326.U4ZP7G44ORSI6FJB.H77T6X4NU2GWZ52TUWVWIOXICT}` | 2026-09-27 22:49 |
| Excavation (ID 119) | Reverse Engineering | 100 | `LBCA3XXNQWLC7K7L` (`POCTF{LBCA3XXNQWLC7K7L}`) | 2026-09-27 23:19 |
| The Shape of a Query (ID 81) | Web Exploitation | 100 | `POCTF{81.326.HM4L7IC5Y5WVAZES.RX2KAXEHIDX4ZBH5HTAXEIF6SM}` | 2026-09-27 21:47 |

---

## 📝 Operator Notes
- Target #1: `osint/99` -> Hoàn thành xuất sắc giải mã bóng đổ mặt trời, tọa độ Beirut, looted 400 pts.
- Target #2: `reverse/excavation` -> Phân tích cấu trúc file `.sav`, khôi phục khóa XOR 8-byte chu kỳ (`0x20878e9ae732336e`), giải mã nhật ký S1D12 ("First things first"), trích xuất chữ cái đầu của 16 item -> Token `LBCA3XXNQWLC7K7L`. Đã submit và verify thành công.
- Target #3: `web/shape-of-query` -> Khai thác lỗ hổng GraphQL BOLA qua duyệt quan hệ lồng nhau (`me -> team -> members -> privateNotes`), trích xuất thành công cờ trong tài khoản Lead Admin. Đã submit và lưu trữ full writeup.
