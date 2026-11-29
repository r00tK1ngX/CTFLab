# VISUALIZE — notes (l3m0nCTF / Misc / id 138 / BabaYaga / "THE MENTALIST — EPISODE 4")

Trạng thái: **BLOCKED** — mở được sealed file (nhờ EP3) nhưng chưa giải được "word at the door"
=> chưa mở được `referral.sealed` => **chưa có flag**.

## Chuỗi phụ thuộc (đã giải)
EP4 seal cần 2 thứ từ EP3 (`CHAIN OF CUSTODY`, id 137):
- reference của finding = `L3m0n{7667c0fdbaa8583479e71b5c32b50713}`
- tên người bị nêu trong finding = `MIRIAM TESSARO`

Mở được:
```bash
python3 unseal.py PS-2026-1182.sealed \
  --seal 'L3m0n{7667c0fdbaa8583479e71b5c32b50713}' --name 'MIRIAM TESSARO' --out released
```
→ `ps_response.txt`, `tessaro_mail_outside.csv`, `circular_71.pdf`, `referral.sealed`.

## Dữ kiện từ PS-2026-1182
- Miriam Tessaro (badge 1187), Records/Imaging, tip line case 06-1147; nghỉ 30/01/2015.
- Mail ngoài: `circular_71.pdf` = "The Circular", Summer 2014, số 71, của tổ chức **Visualize** (The Valley Rooms),
  nhận 2014-07-21.
- 2014-08-11 cô ta xin đối tác gửi về nhà.
- `referral.sealed` cần: **(1) the word she was told to give at the door**, **(2) name of the person she answered to,
  as the circular prints it** (n=262144, salt 0d2484e2bab694b9c464f7093b53e043).

## circular_71.pdf (tự parse, 4 trang, PDF 1.4 viết tay)
- Trang 1: thư Founder (Simon Aldridge), tin Valley Rooms, nhắc Ridge House, Lodi Rooms, Vivian Ashe.
- Trang 2: lịch sinh hoạt, **WHO KEEPS WHAT**: Greta Lindqvist (Director), Judith Cairns, Pauline Ortega,
  Helen Briscoe, Owen Maddox, Carl Bennett (Registrar), Ruth Ferrand (Treasurer); 30 thành viên mới.
- Trang 3–4: "FOR THE INNER ROOMS" = **1499 con số, 18 số/dòng, 84 dòng** (Courier 10).
- **DECOY**: trang 4 có chữ màu trắng (1.000 1.000 1.000 rg):
  `for the one who reads what was not written for them. L3m0n{s33_wh4t_y0u_w4nt_t0_s33}`
  → không phải flag (đúng motif "see what you want to see" của tác giả).
- Metadata sạch (Title/Author/Subject/CreationDate 2014-07-18 21:45 -07:00), không có annotation/object ẩn.

## Phân tích grid số (đã làm, chưa phá được)
| Thuộc tính | Giá trị |
| :--- | :--- |
| Số lượng | 1499, 18 cột × 84 dòng (dòng cuối 5 số) |
| Distinct | **69** giá trị: 12..98 (62 giá trị) + 149(38), 154(19), 261(11), 317(3), 339(2), 645(2), 727(2) |
| IC toàn chuỗi | 0.0162 (≈ 1/69 = 0.0145) — gần random; entropy 5.95 bit |
| Cấu trúc | **homophone base 26**: các giá trị cùng `n mod 26` hơn kém nhau đúng bội số 26
  (vd residue 0 = {26,52,78}; residue 13 = {13,39,65,91}; residue 1 = {27,53,79,261,339}) ⇒ n = letter + 26·k, k∈0..27 |
| Hệ quả | `n mod 26` cho chuỗi 1499 ký tự trên 26 ký hiệu ⇒ substitution/spaceless; đã thử: Caesar 26 shift,
  keyed alphabet (VISUALIZE, VALLEYROOMS…), từ điển circular (first/last letter, word index, n%len),
  char index (0/1-based, letters-only, các kiểu text), cumulative/rolling, affine/XOR ±k, base 27/28/30 bigram,
  đọc theo cột/boustrophedon, word-search 8 hướng, render ảnh (gray/mod 2/3/4, line plot, pairs plot) — **không ra text** |
| Hill-climb substitution | quadgram model (corpus 428 KB Wikipedia), 10 restart, incremental swap → score/char −13.4
  (quá tệ) ⇒ **không phải substitution 1:1 của tiếng Anh** |

Kết luận tạm: grid là dữ liệu đã bị mã hoá bằng cơ chế chưa xác định (hoặc nhiễu có chủ đích —
"if these pages mean nothing to you, they are not yet for you").

## Brute-force referral.sealed (đã chạy, thất bại)
- 346 từ vựng circular + ~26 cụm từ chủ đề (`VISUALIZE`, `SEE CLEARLY`, `INNER ROOMS`, `OJAI`, `LANTERN MOTH`, …)
  × 9 tên nhân sự trong circular → **~3 100 cặp, tất cả "Release refused"** (scrypt n=262144, ~1 s/lần).
- ⇒ word **không nằm trong vốn từ của circular** (hoặc tên không phải 9 người đó) ⇒ phải giải grid.

## Việc cần làm tiếp
1. Giải grid số (ưu tiên: `n // 26` (biến thể homophone) có mang word-boundary/uppercase không; tương quan với
   dòng/cột; phá như homophonic substitution trên chuỗi `n mod 26` bằng simulated annealing + corpus sạch).
2. Khi có word: `python3 unseal.py referral.sealed --seal '<word>' --name '<name>' --out referral`
   → trong referral có reference = flag EP4 + tên cho EP5.
3. Nếu quá thời gian: xin hint BTC (challenge đang live).

## File
- `src/PS-2026-1182.sealed`, `src/unseal.py`
- `src/released/{ps_response.txt, tessaro_mail_outside.csv, circular_71.pdf, referral.sealed}`
- `/tmp/brute2.py`, `/tmp/brute3.py` (brute seal), `/tmp/vis*.py` (render grid)
