---
title: "SheruBhai"
ctf_event: "l3m0n"
category: "crypto"
difficulty: "Hard"
points: 452
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{T4dpan_7adpan_Tad4p_k3_Mar4_kh4de_h0_k3_Mar4!!!!!!!}"
tags: [crypto, ecdsa, p384, mt19937, gf2, lattice, lll, hnp]
---

# 🚩 [WRITEUP] SheruBhai (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Đề bài chia flag (pad 96 byte) thành hai khóa bí mật `d1`, `d2` của ECDSA trên đường cong **NIST P-384 (`secp384r1`)**. Giai đoạn prequel tạo 14 chữ ký với `k_i = (hi << 192) | (z1 << 160) | lo` từ `MT19937` (`getrandbits`) rồi rò rỉ 550 giá trị `random.random()`. Giải hệ tuyến tính GF(2) từ 550 float thu được toàn bộ 160 bit cao + 64 bit thấp của `k_0` cùng 6 bit cố định trong mỗi word của `k_1..k_{13}`. Thay vì giải SAT/CNF 384-bit bị nghẽn bởi carry-chain, ta chuyển bài toán sang **Lattice Reduction (Kannan embedding LLL)** trên `m = 4` chữ ký (`dim = 92`) để khôi phục `(d1, z1)` trong `0.57s`, từ đó chốt duy nhất state `MT19937` (rank `19,968/19,968`), replay vượt qua khoảng skip `256,791` và khôi phục `d2`.
- **Mục tiêu**: Khôi phục `d1 = flag[:48]` và `d2 = flag[48:]` từ `src/output.txt`.
- **Lỗ hổng chính**: Rò rỉ trạng thái `MT19937` từ `550` output `random.random()` kết hợp với cấu trúc nonce bị ghim cửa sổ giữa `z1` và có các bit cố định sau giải GF(2) ⇒ phá vỡ bằng Lattice LLL + replay PRNG.

---

## 02. TRINH SÁT & PHÂN TÍCH CẤU TRÚC
### A. Căn biên MT19937 của `chall.py`
- `14` chữ ký prequel × `11` word/nonce (`192 + 160 = 352` bit) = `154` word đầu của Block A.
- `550` lần `random.random()` tiêu thụ `1,100` word = `470` word cuối Block A (`235` float) + `624` word Block B (`312` float) + `6` word đầu Block C (`3` float).
- Hệ tuyến tính GF(2) trên 19,968 bit state có hạng `19,207`, để lại `761` bậc tự do nằm trọn trong `154` word prequel (`46` biến tự do trong `k_0`, `55` biến tự do trong mỗi `k_1..k_{13}`):
  - Trong `k_0`: `words 1..7` (**224 bit**) hoàn toàn cố định; chỉ còn `word 0` (`bits 192..223`), `z1` (`bits 160..191`) và `words 8..10` (`bits 64..159`, với 6 bit cố định mỗi word).
  - Trong mỗi `k_i` (`i >= 1`): mỗi word 32-bit có 6 bit cố định (`~0xe9ffdbf7`), đặc biệt gap liên tiếp 2 bit `[25..26]` cho phép tách mỗi word thành 2 chunk (`25` bit và `5` bit).

### B. Nguyên nhân hướng SAT/Z3 trước đó bị treo
- Dù mô hình GF(2) và encoder CNF trong `exploit/solve_cnf.py` hoàn toàn đúng, việc đưa phương trình đồng dư 384-bit `(s_i * k_i ≡ z1 + r_i * d1 mod Q)` vào CDCL SAT (`cadical`/`kissat`, ~1.9M clause) hoặc Z3 LIA/BV khiến solver bị kẹt do chuỗi nhớ (carry-chain) khi nhân hằng số 384-bit và rút gọn modulo `Q`.

---

## 03. QUY TRÌNH KHAI THÁC (LATTICE + MT19937 REPLAY)
1. **Bước 1 (GF(2) Partial State)**: Giải hệ 29,150 phương trình từ 550 float để lấy hằng số và mặt nạ bit chưa xác định của `k_0..k_{13}`.
2. **Bước 2 (LLL trên `m = 4` chữ ký prequel)**:
   - Centering `d1` quanh `"L3m0n{" + 42 * 0x4f` (`|delta| < 48 * 2^328`), `z1` quanh `4 * 0x4f` (`|delta| < 48 * 2^24`) và từng chunk chưa biết của `k_0..k_3` quanh `2^(blen-1)`.
   - Dựng ma trận Kannan embedding kích thước `92 × 92` và chạy `B.LLL()` trong SageMath (`0.57s`) thu được:
     - `d1 = b'L3m0n{T4dpan_7adpan_Tad4p_k3_Mar4_kh4de_h0_k3_Ma'`
     - `z1 = b'SHER'`
3. **Bước 3 (Pin State & Brute Skip `sign_original`)**:
   - Ghim toàn bộ `154` word từ 14 nonce `k_i = s_i^-1 (z1 + r_i d1) mod Q` vào hệ GF(2) → đạt full rank `19,968 / 19,968`, replay khớp 550/550 float.
   - Quét `skip` trong `[0, 2^18 - 1]` bằng `finish.py`: tại `skip = 256791` (`2.0s`), giải 2 chữ ký đầu của `sign_original` thu `z2 = b'Sheru Bhai se bachke rehna warna tadap ke mara!!'` và `d2 = b'r4!!!!!!!}&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&'`, kiểm chứng khớp cả 5 chữ ký trên P-384.

### 💻 PoC / Scripts Hoàn Chỉnh
- Giai đoạn 1+2 (LLL < 1s): [exploit/solve_lattice.py](./exploit/solve_lattice.py)
- Giai đoạn 3 (chốt state + tìm `skip` + xuất flag): [exploit/finish.py](./exploit/finish.py)

---

## 04. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
L3m0n{T4dpan_7adpan_Tad4p_k3_Mar4_kh4de_h0_k3_Mar4!!!!!!!}
```

---

## 05. KIẾN THỨC & BÀI HỌC RÚT RA
- 🧠 **SAT vs Lattice cho ECDSA HNP**: Khi đã có các khoảng bit liên tiếp bị cố định/lộ trên nonce modulo `Q` (dù bị phân tán trong nhiều word của `MT19937`), chỉ cần tách thành các chunk nguyên có biên nhỏ rồi dùng **LLL** giải bài toán cộng tuyến tính modulo `Q` — nhanh hơn SAT/SMT hàng nghìn lần (`0.57s` vs vô hạn).
- 🛠️ **Centering biến**: Dịch tâm từng biến về `[-B/2, B/2]` giúp giảm một nửa cận norm mỗi chiều (tiết kiệm 1 bit/biến), đưa lưới `m = 4` (`dim = 92`) vào vùng giải ngay lập tức của LLL.
