# NOTES — SheruBhai (L3m0nCTF 2026, Crypto, 452đ)

## 1. Đề bài
`chall.py`:
- P-384 (secp384r1), ECDSA tự viết `sign(z,d,k) = (r=x(kG) mod Q, s=(z+r d)/k mod Q)`.
- `flag = pad(flag, 96)`; `d1 = flag[:48]`, `d2 = flag[48:]` → flag nằm trong 2 "private key".
- `sign_prequel(14)`: nonce `k = (hi<<192) | (z1<<160) | lo`, hi=192 bit, lo=160 bit từ
  `random.getrandbits`; `z1 = bytes_to_long(msg1)` (4 ký tự ASCII) — tức **32 bit giữa
  của mọi nonce đều bằng z1**.
- Sau 14 chữ ký: 550 lần `random.random()` → rò rỉ MT19937.
- `sign_original()`: nhảy ngẫu nhiên `os.urandom(3) & 0x3FFFF` từ (tối đa 262143) rồi 5 nonce
  `getrandbits(384)` với key d2.

## 2. Mô hình hoá (đã kiểm chứng bằng ground truth)
- 14 chữ ký × 11 word = **154 word**; 550 float = 1100 word.
  Căn khớp chính xác: 154 + 470 = 624 (block A), 312 float = 624 word (block B), 3 float =
  6 word (block C). Tác giả cố tình chọn số để khớp biên block.
- CPython twist **in-place tuần tự** (nửa sau dùng giá trị đã twist) — sai chỗ này là lệch 100%.
- `getrandbits(k)` = ceil(k/32) word little-endian; `random()` = 27 bit đầu (word1 >> 5) và
  26 bit đầu (word2 >> 6) của 2 output liên tiếp.
- Từ 550 float, dựng hệ GF(2) 19.968 ẩn (624 word × 32 bit): **29.150 phương trình, hạng
  19.207 → còn 761 bậc tự do**. Toàn bộ 761 bit này nằm trong **word 0..153** = đúng các word
  nonce của 14 chữ ký prequel (kể cả word 0 có 31 bit). Kiểm chứng: 3828 bit "mơ hồ", mỗi
  bit là XOR của ≤4 ẩn; words 1..7 xác định hoàn toàn.
- ⇒ Float **không đủ** để chốt state: cần dùng chính 14 phương trình ECDSA prequel.

## 3. Các dạng phương trình
- Trực tiếp: `s_i·k_i = z1 + r_i·d1 + t_i·Q` (ẩn: eps(k_i), d1 336 bit + prefix, z1 32 bit)
- Khử d1 (dùng chữ ký 0): `k_i = α_i·k_0 + β_i·z1 (mod Q)`,
  α_i = r_i·r_0⁻¹·s_0·s_i⁻¹, β_i = s_i⁻¹(1 − r_i·r_0⁻¹) → chỉ còn 133 ẩn (với i=1).
- Hằng đẳng thức dùng để mã hoá CNF (Q = order, **KHÔNG phải** P = 2³⁸⁴−2¹²⁸−2⁹⁶+2³²−1):
  `k_i + M·RCOMP + Q² = α·k_0 + β·z1 + (M<<384)`, M = m + Q ∈ [0,2Q), RCOMP = 2³⁸⁴ − Q
  (popcount 96 ⇒ rẻ).
- Mọi phép nhân đều là **hằng × biến** ⇒ chỉ cần mạch cộng (Wallace theo cột), không có
  multiplier biến×biến.

## 4. Đường dò đã thử (đắt giá)
- z3 LIA/BitVec thuần: quá chậm với số 384-bit (treo > 4 phút, hàng GB RAM).
- CNF tự sinh (cadical/kissat): ~1,9M clause cho 1 phương trình reduced (133 ẩn).
- **Các bug encoder đã gặp và đã sửa** (ghi lại để không lặp lại):
  1. twist in-place (mảng cũ vs tuần tự) — sai thì hệ GF(2) vô nghiệm.
  2. ánh xạ bit float đảo (bit MSB ↔ LSB của a/b).
  3. `temper` là ánh xạ GF(2)-tuyến tính nhưng phải áp lên **word đã temper** cho nonce.
  4. phân rã `2³⁸⁴−2¹²⁸−2⁹⁶+2³²−1` là của **P**, không phải Q → dùng RCOMP = 2³⁸⁴−Q.
  5. thương `t_i`/`m_i` **có thể âm** → phải nới cận (M = m+Q ∈ [−2⁴⁰, 2Q)).
  6. bit có hằng 1 bị **tính hai lần** (vừa +hằng vừa dùng literal đã phủ định).
  7. thứ tự bit byte của z1 trong ràng buộc printable bị đảo (d1 đúng, z1 sai).
  8. so sánh L==R: nhánh `b is False` thêm `[a]` thay vì `[-a]` → sinh unit clause mâu thuẫn.
  Sau mỗi bug: kiểm chứng bằng cách **ghim ground truth** vào CNF (phải SAT) trước khi solve.

## 5. Trạng thái — ĐÃ GIẢI XONG (Lattice LLL + `finish.py`)
- **Tại sao SAT/Z3 trước đó bị kẹt**: chuyển phương trình nhân hằng-biến + modulo 384-bit sang ~1.9M clause CNF (`cadical`/`kissat`) hoặc Z3 LIA/BV khiến carry-chain bùng nổ tìm kiếm.
- **Lời giải nhanh (< 3 giây tổng cộng)** qua [exploit/solve_lattice.py](exploit/solve_lattice.py) + [exploit/finish.py](exploit/finish.py):
  - Từ cấu trúc bit chưa xác định của `k_0` (`words 1..7` = 224 bit cố định, chỉ có `word 0` + `words 8..10` + `z1`) và `k_1..k_3` (tách mỗi word tại gap `[25..26]` thành 2 chunk nhỏ), kèm centering `d1` quanh `L3m0n{` + `0x4f` và `z1` quanh `0x4f`, dựng ma trận Kannan embedding (`m=4`, `dim=92`).
  - Sage `B.LLL()` giải trong **0.57s**:
    - `d1 = 0x4c336d306e7b54346470616e5f37616470616e5f54616434705f6b335f4d6172345f6b683464655f68305f6b335f4d61` (`b'L3m0n{T4dpan_7adpan_Tad4p_k3_Mar4_kh4de_h0_k3_Ma'`)
    - `z1 = 0x53484552` (`b'SHER'`)
  - Chạy `finish.py` xác thực 14/14 chữ ký prequel, chốt state MT19937 duy nhất (rank 19968/19968), replay 550/550 float, tìm `skip = 256791` trong `2.0s` (`z2 = b'Sheru Bhai se bachke rehna warna tadap ke mara!!'`), khôi phục `d2 = b'r4!!!!!!!}&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&'`.
  - Flag: `L3m0n{T4dpan_7adpan_Tad4p_k3_Mar4_kh4de_h0_k3_Mar4!!!!!!!}`
