# 📝 RECON NOTES: almost_random (CRYPTO) — L3m0nCTF 2026

## 0. Nguồn & truy cập
- Challenge id **70**, tên `Almost Random`, Crypto, dynamic TRP (304 → 288 TRP lúc nộp),
  100 solves khi bắt đầu, **by s4nj41**, channel "Gadget Galaxy".
- Board: `https://play.l3m0nctf.xyz/board/almost_random`
- Platform tự viết (không phải CTFd stock): cookie session tên **`__Host-session`**
  (dạng `<uuid>.<27 ký tự base64url>`, 64 ký tự). Gửi cookie với tên `session` ⇒ 302 về `/login`.
- Submit flag: `POST /api/v1/challenges/attempt` (JSON `{"challenge_id":70,"submission":"..."}`)
  **bắt buộc header `CSRF-Token: <meta csrf-token>`**; thiếu ⇒ 403 `not readable by the server`.
  `X-CSRFToken` không được chấp nhận (khác CTFd chuẩn).
- `max_attempts: 0` (không giới hạn), rate-limit 10 lần sai/phút/studio.

## 1. Files
```
src/challenge.py   1881 B
src/output.txt      594 B
```
`output.txt`: 5 bản ghi `ct[i] = <hex>`, i = 0..3 là log hệ thống, i = 4 là flag đã mã hoá.
```
ct[0] 46 B   ct[1] 48 B   ct[2] 47 B   ct[3] 47 B   ct[4] 31 B
```

## 2. Điểm gãy trong `challenge.py`
```python
def encrypt(key, plaintext):
    nonce = b'\x00'*8                      # FIXED NONCE
    cipher = AES.new(key, AES.MODE_CTR, nonce=nonce)   # initial_value = 0 mặc định
    return cipher.encrypt(plaintext)
```
CTR biến AES thành **stream cipher**: `C = P XOR keystream`, với keystream = AES(key, nonce||counter)
sinh độc lập với plaintext. Nonce cố định + counter luôn bắt đầu từ 0 cho **mọi** message
⇒ cả 5 message dùng **cùng một keystream** (many-time pad). Nonce không random ⇒ tên bài
"Almost Random" chính là hint.

Hệ quả: `C_i XOR C_j = P_i XOR P_j` → biết 1 plaintext là suy ra được keystream, và
keystream đó mở được flag.

## 3. Khai thác
```
ks = ct[0] XOR "SYSTEM: Server started at 2024-01-15T08:00:00Z"     # 46 byte
flag = ct[4] XOR ks[:31]
```
Kiểm chứng chéo: keystream suy từ ct[1], ct[2], ct[3] (dùng plaintext tương ứng, đều lấy
từ `messages[]` trong challenge.py) **trùng khít 46 byte với ks của ct[0]**
⇒ giả thiết nonce reuse là chắc chắn, không phải trùng hợp.

```
ks[0:16] = 1d ac ef 2d 1b 77 62 50 6a 56 f6 17 65 3c 19 c0
ct[4]     = 51 9f 82 1d 75 0c 0c 60 04 35 c5 48 17 0f 6c b3 74 0c 20 c0 2b cc 38 f1 59 70 ed a2 01 38 b6
flag      = L3m0n{n0nc3_r3us3_1s_d4ng3r0us}
```

## 4. Nộp & xác nhận (bằng chứng từ server)
```
POST /api/v1/challenges/attempt  {"challenge_id":70,"submission":"L3m0n{n0nc3_r3us3_1s_d4ng3r0us}"}
-> {"status":"correct","message":"Correct","l3mon":{"value":288,"solves":104,...}}   HTTP 200
GET /api/v1/challenges/70 -> solved_by_me=true, attempts=1, value=288
GET /api/v1/users/me      -> score=1224
```

## 5. Bẫy / ghi chú
- `flags`-style: bài không có server, không cần instance — chỉ 2 file tĩnh.
- Đừng đi tìm weakness của SHA-256 hay brute force key: key 256-bit từ `master_secret.key`
  không có trong tay; toàn bộ lỗi nằm ở **nonce cố định**.
- Khác CTFd chuẩn: CSRF header là `CSRF-Token` (không phải `X-CSRFToken`) → nếu cứ 403 thì
  kiểm meta tag `csrf-token` trong HTML board.
