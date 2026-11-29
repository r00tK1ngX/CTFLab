---
title: "Passgen Epoch"
ctf_event: "L3m0nCTF 2026"
category: "crypto"
difficulty: "Easy"
points: 320
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{7f81a007e85aee91ded410d1cef3cfcf}"
tags: [crypto, prng, mersenne-twister, seed-recovery, brute-force, python-random]
---

# 🚩 [WRITEUP] Passgen Epoch (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Tool mã hoá dùng **`random` (Mersenne Twister) của Python** để sinh keystream, seed là
> `int(time.time())`. Vì telemetry nói tool chạy trong **tháng 10/2026**, không gian seed chỉ
> còn ~2.68 triệu giá trị ⇒ brute force timestamp, dò plaintext "trông như văn bản", là ra flag.

- **Mục tiêu**: giải mã `encrypted_3.txt` (669 byte hex) để lấy `L3m0n{...}`.
- **Lỗ hổng chính**: PRNG **không mã hoá an toàn** + seed từ **đồng hồ hệ thống** (entropy cực thấp).
- **Kết quả**: seed `1792411200` (2026-10-19 12:00:00 UTC) → `L3m0n{7f81a007e85aee91ded410d1cef3cfcf}`
  (320 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage

```bash
file src/generator_5.py src/encrypted_3.txt
# generator_5.py : Python script 851 B
# encrypted_3.txt: ASCII hex, 1338 ký tự = 669 byte ciphertext
```

### B. Điểm gãy

```python
import random, time

def encrypt(data: bytes, seed: int) -> bytes:
    random.seed(seed)
    keystream = bytes(random.randint(0, 255) for _ in range(len(data)))
    return bytes(d ^ k for d, k in zip(data, keystream))

# seed = int(time.time())   # executed during October 2026
```

Ba vấn đề chồng lên nhau:

1. **Thuật toán sai**: Mersenne Twister là PRNG thống kê, không phải CSPRNG — keystream
   hoàn toàn xác định bởi seed, không có nonce.
2. **Entropy của seed quá thấp**: `int(time.time())` trong tháng 10/2026 chỉ có
   `31 × 86400 = 2,678,400` giá trị. Kể cả ±1 ngày cho timezone cũng chỉ ~2.85M.
3. **Không có integrity**: XOR thuần, không MAC — không cần "phá" gì, chỉ cần đúng seed.

Chi tiết kỹ thuật quan trọng khi mô phỏng lại:

```
random.randint(0, 255)  ->  randrange(256)  ->  _randbelow(256)
                        ->  getrandbits(9)  + reject nếu >= 256
```

⇒ Mỗi byte keystream tiêu thụ **9 bit** từ MT, có thể phải gọi 2 lần. Mô phỏng bằng
`getrandbits(8)` sẽ ra keystream khác ngay từ byte đầu. (`random.seed(int)` dùng
`init_by_array` trên các word 32-bit little-endian của seed.)

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Dạy nguyên tắc: **seed phải có entropy không đoán được**; `time.time()` là seed tệ nhất.
  - Tên bài "Passgen **Epoch**" = epoch time; mô tả nhấn "reconstruct the execution timestamp"
    ⇒ tác giả chỉ thẳng vào hướng brute force timestamp.
  - Tác giả chủ động **giới hạn không gian seed** (tháng 10/2026) để bài giải được trong
    vài chục giây — đây là thiết kế có chủ đích, không phải sơ hở.
  - Plaintext tự mô tả lại lỗi ("The developer used Python's standard PRNG ... seeded with
    the Unix epoch timestamp") — kiểu "self-documenting challenge", xác nhận hướng giải đúng.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. Cố phân tích ciphertext như XOR nhiều lần (many-time pad) — chỉ có **một** ciphertext,
     không có known plaintext, không có cách nào trừ brute seed.
  2. Tìm lỗi trong "thuật toán XOR" thay vì ở **nguồn keystream**.
  3. Bỏ qua chi tiết `randint(0,255)` ≠ `getrandbits(8)` ⇒ mô phỏng sai, quét sạch 2.85M seed
     mà không thấy gì (tôi đã mất một vòng vì đúng lỗi này: `getrandbits(9)` + rejection).
  4. Lọc ứng viên bằng 8 byte đầu rồi **chỉ in 20 kết quả đầu tiên** ⇒ tưởng trượt.
     Plaintext thật ra bắt đầu bằng `CLASSIFIED ...` (8 byte đầu đều printable, seed nằm
     trong danh sách 1311 ứng viên nhưng không được in ra).
  5. Quên timezone: seed đúng là `12:00:00 UTC` (mốc tròn) — nếu chỉ quét giờ ICT hay lệch
     ngày là trượt; phải quét ±1 ngày.

- ⚡ **Intended vs Unintended**:
  - **Intended**: brute force toàn bộ timestamp tháng 10/2026 → decrypt → flag. Đúng như solve.
  - **Unintended khả dĩ**: (a) recover trạng thái MT nếu có ≥ 2496 byte known plaintext — bài
    không cho; (b) viết lại MT seeding bằng C để quét nhanh hơn (đã làm, chỉ là tối ưu hoá,
    cùng một hướng); (c) đoán seed "mốc tròn" 12:00:00 nếu nhận ra tác giả hay dùng giờ đẹp —
    nhưng đó là may mắn, không phải solve đúng.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Chuẩn bị**: `ct = bytes.fromhex(open('src/encrypted_3.txt').read().strip())` (669 byte).
2. **Xác định range seed**: `calendar.timegm((2026,9,30,0,0,0))` → `calendar.timegm((2026,11,2,0,0,0))`
   = 2,851,200 seed (±1 ngày cho timezone).
3. **Stage 1 — lọc rẻ**: mỗi seed chỉ sinh 4 byte keystream (đúng `getrandbits(9)` + reject),
   giữ seed nếu `ct[i] ^ ks[i]` printable. Kết quả: **61,198 ứng viên / 18.8 s**.
4. **Stage 2 — chấm điểm**: sinh 64 byte, đếm số byte printable; ngưỡng ≥ 56/64.
   Kết quả: **1 ứng viên duy nhất**.
5. **Stage 3 — giải mã toàn bộ**: seed `1792411200` → plaintext là incident report, chứa flag.
6. **Kiểm tra**: plaintext 669 byte, 666/669 printable (3 byte còn lại là UTF-8 em dash
   `e2 80 94`), đúng format `L3m0n{32 hex}`.

```
seed = 1792411200
UTC  = 2026-10-19 12:00:00
ICT  = 2026-10-19 19:00:00 (+7)

CLASSIFIED — INTERNAL INCIDENT REPORT
...
DECRYPTION AUTHORIZATION KEY:
L3m0n{7f81a007e85aee91ded410d1cef3cfcf}
```

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/crypto/passgen_epoch
python3 solve.py     # ~21 s, in plaintext + FLAG
```
Code: `./solve.py` (3 stage: lọc 4 byte → chấm 64 byte → decrypt full).
Bản C tăng tốc (init_by_array + genrand + rejection y hệt CPython, quét 3.2M seed/19 s)
đã dùng để đối chiếu: `~/.hermes/cache/scratch/mtbrute.c`.

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{7f81a007e85aee91ded410d1cef3cfcf}
```

Bằng chứng server-side:
```
attempt -> {"success":true,"data":{"status":"correct","message":"Correct",
            "l3mon":{"value":320,"solves":96,...}}}   HTTP 200
```

---

## 06. KIẾN THỨC & BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - Seed từ thời gian ⇒ bài toán trở thành **brute force không gian thời gian**, không phải
    cryptanalysis.
  - `randint(0,255)` của CPython = `getrandbits(9)` + rejection; mọi mô phỏng phải bám đúng
    implementation detail.
  - Lọc nhiều tầng: kiểm tra rẻ (4 byte) trước, chấm điểm đắt (64 byte) sau — giảm 2.85M
    xuống 61k xuống 1.
  - Văn bản có thể chứa UTF-8 (em dash) ⇒ đừng dùng "all printable" tuyệt đối, dùng **tỷ lệ**.
- 🛠️ **Công cụ**: Python thuần ~21 s; bản C (MT19937 + init_by_array) ~19 s cho 3.2M seed —
  dùng khi cần range rộng hơn hoặc nhiều ciphertext.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Mô phỏng `randint` bằng `getrandbits(8)` ⇒ keystream sai hoàn toàn.
  - Chỉ in 20 ứng viên đầu rồi kết luận "không có seed đúng" — seed đúng vẫn nằm trong list.
    **Quy tắc: đừng bao giờ kết luận từ mẫu in ra; hãy chấm điểm toàn bộ.**
  - Bỏ qua timezone: seed là mốc tròn 12:00 UTC.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để**:
  - Không dùng `random` cho mật mã. Dùng `secrets.token_bytes`, `os.urandom`, hoặc trực tiếp
    AEAD: `AESGCM(key).encrypt(nonce, data, None)` / `ChaCha20Poly1305`.
  - Nonce ngẫu nhiên 96-bit cho mỗi message, gửi kèm ciphertext; không dẫn xuất key/nonce từ
    thời gian.
  - Nếu buộc phải derive từ password: dùng KDF có salt + cost (scrypt/Argon2/PBKDF2) chứ
    không phải seed = timestamp.
- 🔒 **Defense-in-depth**:
  - Code review rule: cấm `random` trong module crypto (lint rule/chặn import).
  - Thêm MAC/AEAD để phát hiện ciphertext bị sửa; rotate key định kỳ.
  - Log/telemetry không nên tiết lộ thời điểm chạy tool ở độ phân giải giây (ở đây chính
    telemetry "October 2026" đã thu hẹp không gian seed xuống 2.7M).
