# 📝 RECON NOTES: passgen_epoch (CRYPTO) — L3m0nCTF 2026

## 0. Nguồn & truy cập
- Challenge id **64**, `Passgen Epoch`, Crypto, dynamic TRP (331 → 320 TRP lúc nộp),
  93 solves khi bắt đầu, 96 solves khi nộp.
- Board: `https://play.l3m0nctf.xyz/board/passgen_epoch`
- Files (link `/files/<hash>/<name>?token=...`, hạn ~10 phút):
  - `src/generator_5.py`  851 B
  - `src/encrypted_3.txt` 1338 B (hex, 669 byte ciphertext)
- Mô tả: tool mã hoá chạy trên server **trong tháng 10/2026**; phải dựng lại timestamp
  và giải mã "classified incident record".

## 1. Điểm gãy trong `generator_5.py`
```python
def encrypt(data, seed):
    random.seed(seed)                       # seed = int(time.time())
    keystream = bytes(random.randint(0, 255) for _ in range(len(data)))
    return bytes(d ^ k for d, k in zip(data, keystream))
```
- Dùng `random` (Mersenne Twister) — **PRNG phi mã hoá**, không phải CSPRNG.
- Keystream hoàn toàn là hàm của `seed`; seed = `int(time.time())` ⇒ chỉ ~2.7M khả năng
  trong tháng 10/2026 (`31 × 86400 = 2,678,400`).
- Không có nonce/IV riêng, không có MAC. Biết seed = giải mã được.
- `random.randint(0,255)` = `_randbelow(256)` = `getrandbits(9)` + rejection (giá trị ≥256 bị
  loại) ⇒ muốn mô phỏng nhanh phải làm đúng vòng lặp này, không thể dùng `getrandbits(8)`.

## 2. Cách giải
1. Duyệt `seed` trong `[2026-09-30, 2026-11-02)` UTC (2,851,200 seed; ±1 ngày để phủ mọi
   timezone — seed đúng là 12:00:00 UTC nên rất nhạy với giả định giờ).
2. **Stage 1** (rẻ): chỉ sinh 4 byte keystream đầu, giữ seed nếu 4 byte plaintext tương ứng
   printable → 61,198 ứng viên (18.8 s).
3. **Stage 2**: sinh 64 byte keystream cho các ứng viên, chấm điểm printable ≥ 56/64 →
   còn **1** ứng viên duy nhất.
4. **Stage 3**: giải mã toàn bộ 669 byte, in plaintext + tìm `L3m0n{...}`.
5. (Đã thử thêm bản C `mtbrute.c`: init_by_array + genrand + rejection y hệt CPython →
   quét 3.2M seed trong ~19 s; kết quả trùng khớp Python. Dùng khi cần range rộng hơn.)

## 3. Kết quả
```
seed = 1792411200 = 2026-10-19 12:00:00 UTC = 19:00:00 ICT (+7)
```
Plaintext (669 byte, UTF-8; 666/669 byte printable — 3 byte còn lại là em dash U+2014
`e2 80 94`):
```
CLASSIFIED — INTERNAL INCIDENT REPORT
=====================================
Security Advisory: SEC-2026-10-PRNG
Status: COMPROMISED
... (nội dung tự mô tả cách solve)
DECRYPTION AUTHORIZATION KEY:
L3m0n{7f81a007e85aee91ded410d1cef3cfcf}
```

## 4. Nộp & xác nhận (server-side)
```
POST /api/v1/challenges/attempt  {"challenge_id":64,"submission":"L3m0n{7f81a007e85aee91ded410d1cef3cfcf}"}
-> {"success":true,"data":{"status":"correct","message":"Correct",
    "l3mon":{"value":320,"solves":96,...}}}      HTTP 200
```

## 5. Bẫy / ghi chú
- Đừng đi tìm lỗi "toán học" trong XOR — toàn bộ lỗi là **nguồn random**.
- Đừng dùng `getrandbits(8)` để mô phỏng `randint(0,255)`: sai ngay byte đầu
  (`_randbelow` lấy 9 bit rồi reject ≥256).
- Đừng decode ciphertext bằng latin1 rồi kết luận "plaintext rác": plaintext có 3 byte UTF-8
  (`e2 80 94`). Lần đầu tôi lọc "8 byte đầu printable" và chỉ in 20 ứng viên đầu tiên nên
  tưởng trượt; seed đúng vẫn nằm trong 1311 ứng viên, chỉ là không được in ra.
  ⇒ Luôn in/kiểm tra **toàn bộ** danh sách ứng viên hoặc chấm điểm bằng tỷ lệ printable,
  đừng kết luận từ một mẫu in ra.
- Range ±1 ngày là cần thiết nếu server dùng giờ local; seed thực tế là mốc tròn
  `12:00:00 UTC` nên nếu lệch timezone 1 ngày là trượt.
