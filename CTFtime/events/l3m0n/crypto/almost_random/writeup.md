---
title: "Almost Random"
ctf_event: "L3m0nCTF 2026"
category: "crypto"
difficulty: "Easy"
points: 288
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{n0nc3_r3us3_1s_d4ng3r0us}"
tags: [crypto, aes-ctr, nonce-reuse, many-time-pad, known-plaintext]
---

# 🚩 [WRITEUP] Almost Random (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Tác giả dùng **AES-256-CTR** nhưng lại để **nonce cố định `\x00`×8** cho mọi message.
> CTR là stream cipher nên nonce+counter lặp ⇒ **keystream bị tái sử dụng** (many-time pad).
> Bốn message log có plaintext đã biết (in trong `challenge.py`) nên recover được keystream,
> XOR với `ct[4]` là ra flag.

- **Mục tiêu**: giải mã entry `ct[4]` trong `output.txt`.
- **Lỗ hổng chính**: `AES.new(key, AES.MODE_CTR, nonce=b'\x00'*8)` — nonce không đổi và
  `initial_value` mặc định = 0 ⇒ mọi message dùng chung keystream.
- **Kết quả**: `L3m0n{n0nc3_r3us3_1s_d4ng3r0us}` (288 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage ban đầu

```bash
curl -H 'Cookie: __Host-session=<uuid>.<sig>' https://play.l3m0nctf.xyz/board/almost_random
# -> 2 file: challenge.py (1881 B), output.txt (594 B)
```

`output.txt` chứa 5 bản ghi:
```
ct[0] 46 B    ct[1] 48 B    ct[2] 47 B    ct[3] 47 B    ct[4] 31 B
```
8 byte đầu của `ct[0..3]` **giống hệt nhau** (`4ef5bc795e3a5870`) — dấu hiệu kinh điển của
keystream reuse.

### B. Điểm gãy

```python
def encrypt(key, plaintext):
    # Fixed nonce ensures consistent message ordering in the archive
    nonce = b'\x00\x00\x00\x00\x00\x00\x00\x00'
    cipher = AES.new(key, AES.MODE_CTR, nonce=nonce)
    return cipher.encrypt(plaintext)
```

- CTR mode: `keystream_block_j = AES_enc(key, nonce || (initial_value + j))`,
  `ciphertext = plaintext XOR keystream`.
- `nonce` cố định **và** `initial_value = 0` cho mỗi lần gọi ⇒ message thứ 0, 1, 2, …, đều
  dùng **cùng** chuỗi keystream từ block 0.
- Vì vậy `ct[i] XOR ct[j] = pt[i] XOR pt[j]`: biết 1 plaintext ⇒ có keystream ⇒ giải mọi
  ciphertext khác có cùng (hoặc ngắn hơn) độ dài.

Điểm mấu chốt: **AES-256 không hề yếu**; cái sai là *cách dùng*. Tên bài "Almost Random"
chính là hint: nonce "gần như" ngẫu nhiên nhưng thực chất là hằng số.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Dạy nguyên tắc: **stream cipher = không bao giờ tái sử dụng (key, nonce, counter)**.
  - Tác giả cố tình đưa 4 plaintext "log hệ thống" vào source để người chơi có **known
    plaintext** — đủ để lấy 46 byte keystream, dài hơn flag 31 byte.
  - Comment `# Fixed nonce ensures consistent message ordering in the archive` là lời bao
    biện rất "người thật": sai lầm xuất phát từ mục tiêu khác (giữ thứ tự), không phải cẩu thả.
  - Chọn AES-256 để tạo cảm giác "unbreakable" và đẩy người chơi đi tìm lỗi ở cipher thay vì
    ở mode of operation.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Nhảy vào phân tích `hashlib.sha256(secret)` / brute force `master_secret.key` — vô vọng,
    key 256-bit và không có trong tay.
  - Cố tấn công AES-256 bằng cryptanalysis — không có đường.
  - Nhìn `ct` dài ngắn khác nhau rồi tưởng là mỗi message có nonce riêng.
  - Dùng `C_i XOR C_j` rồi đoán plaintext kiểu two-time-pad thủ công — không cần, vì plaintext
    đã có sẵn trong script.

- ⚡ **Intended vs Unintended**:
  - **Intended**: nonce reuse + known plaintext ⇒ recover keystream ⇒ flag. Đây là solve của bài.
  - **Unintended (nếu có)**: bất kỳ nguồn plaintext nào khác cho cùng prefix (ví dụ header log
    chuẩn đoán được) cũng đủ; nhưng source đã "tặng" plaintext nên không cần.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Xác nhận reuse**: 8 byte đầu của `ct[0..3]` trùng nhau; `ct[0..3]` đều dài ≥ 46 byte.
2. **Recover keystream** từ `ct[0]` với plaintext đã biết:
   ```
   ks = ct[0] XOR b"SYSTEM: Server started at 2024-01-15T08:00:00Z"   # 46 byte
   ```
3. **Kiểm chứng chéo**: recover keystream từ `ct[1]`, `ct[2]`, `ct[3]` với plaintext tương ứng
   trong `messages[]` → cả 4 keystream trùng khít 46 byte. Nếu không trùng, giả thiết sai.
4. **Giải flag**: `flag = ct[4] XOR ks[:len(ct[4])]` → `L3m0n{n0nc3_r3us3_1s_d4ng3r0us}`.
5. **Kiểm tra ngược**: `flag XOR ks == ct[4]`, flag printable, đúng format `L3m0n{...}`.
6. **Nộp**: `POST /api/v1/challenges/attempt` với header `CSRF-Token` ⇒ `status: correct`,
   value 288, solves 104.

```
ks[0:16] = 1dacef2d1b7762506a56f617653c19c0
```

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/crypto/almost_random
python3 solve.py
# [+] Keystream reuse confirmed tren 46 byte
# [+] FLAG: L3m0n{n0nc3_r3us3_1s_d4ng3r0us}
```
Code: `./solve.py` (chỉ stdlib; `load_cts` / `xor` / kiểm tra chéo 4 keystream).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{n0nc3_r3us3_1s_d4ng3r0us}
```

Bằng chứng server-side:
```
attempt -> {"success":true,"data":{"status":"correct",...,"l3mon":{"value":288,"solves":104}}}
GET /api/v1/challenges/70 -> solved_by_me=true, attempts=1
GET /api/v1/users/me      -> score=1224
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - CTR/OFB/ChaCha = stream cipher: `(key, nonce, counter)` chỉ được dùng **một lần**.
  - Keystream reuse ⇒ `C1 XOR C2 = P1 XOR P2`; có known plaintext là mở được toàn bộ.
  - "Cipher mạnh + mode dùng sai" là lớp lỗi phổ biến nhất trong crypto CTF.
- 🛠️ **Công cụ**: script Python stdlib là đủ; kiểm chứng chéo nhiều cặp known-plaintext để
  chắc chắn không phải trùng hợp ngẫu nhiên.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Đi tìm lỗi trong SHA-256/AES thay vì đọc kỹ 3 dòng tạo cipher.
  - Bỏ qua việc kiểm tra 8 byte đầu giống nhau — dấu hiệu rẻ tiền nhất để phát hiện reuse.
- 🧾 **Ghi chú platform**: submit cần `CSRF-Token` (không phải `X-CSRFToken`), cookie tên
  `__Host-session`; đọc `max_attempts` trước khi nộp.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để**:
  - Sinh nonce **ngẫu nhiên 96-bit** cho mỗi message (`Crypto.Random.get_random_bytes(12)`),
    hoặc để thư viện tự sinh (`AES.new(key, AES.MODE_CTR)` trả `cipher.nonce`).
  - Lưu nonce kèm ciphertext (`nonce || ct`) để giải mã.
  - Với dữ liệu cần chống sửa: dùng **AES-GCM** hoặc **ChaCha20-Poly1305** (AEAD) —
    vừa bảo mật vừa phát hiện tampering; CTR thuần không có integrity.
- 🔒 **Defense-in-depth**:
  - Test tự động: fail nếu encrypt 2 message với cùng `(key, nonce)` — property-based test.
  - Review code theo checklist mode-of-operation (không chỉ "dùng AES là xong").
  - Rotate key định kỳ; tách key theo mục đích (log vs flag) để giảm blast radius khi lộ.
