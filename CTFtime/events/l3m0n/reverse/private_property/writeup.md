---
title: "Private Property"
ctf_event: "l3m0n"
category: "reverse"
difficulty: "Medium / Hard"
points: 421
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{ddc5ed8c4be290cedf8f2d2c631b5398}"
tags: [reverse, android, jni, ecdsa, hnp, lll, png]
---

# 🚩 [WRITEUP] Private Property (REVERSE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Ảnh PNG chứa một APK ẩn trong các custom chunk `pPxA` (mã hoá XOR bằng SHA-256 của `IHDR + unfiltered scanlines`). Native library trong APK (`libprivate_property_core.so`) cài đặt hàm sinh ECDSA nonce giả mạo `libgcrypt` (`gcry_ecc_ecdsa_generate_nonce`) chỉ điền 40 bit từ LCG vào byte `[5..9]` của nonce 256-bit (216 bit còn lại bằng 0), cho phép dùng **Hidden Number Problem (HNP + LLL)** trên các chữ ký `secp256k1` trong `assets/vault.bin` để khôi phục private key `d` và giải mã flag.
- **Mục tiêu**: Khôi phục 64-hex master private key `d` cho `vault.bin` để mở khóa flag.
- **Lỗ hổng chính**: Weak ECDSA nonce generation (`k_i = u_i · 2^176`, `u_i < 2^40`) dẫn tới khôi phục khóa bí mật qua lattice reduction (LLL).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (PNG → APK → Native `.so`)
```bash
file src/private_property.png   # PNG 371x339 RGB
exiftool src/private_property.png
# Key Hint: SHA-256(IHDR data followed by every unfiltered scanline)
```
- `private_property.png` chứa 6 chunk `pPxA`: 3 chunk lặp khối 32 byte là decoy, 3 chunk còn lại XOR với `key = SHA256(IHDR + unfiltered_scanlines)` theo thứ tự byte đầu `[0, 1, 2]` rồi inflate zlib ra `payload.apk`.
- Bên trong APK có `assets/vault.bin` (`PRIVPROP2`, 6,566 B), `classes.dex` (`MainActivity`, `NativeBridge`) và `lib/{x86_64,arm64-v8a}/libprivate_property_core.so`.

### B. Mổ Xẻ Điểm Gãy Mã Nguồn (`libprivate_property_core.so`)
1. `decryptVault` (`0x2910`):
   - Kiểm tra anti-debug qua `/proc/self/status` (`TracerPid != 0`).
   - Parse `vault.bin`: kiểm tra magic `"PRIVPROP2"`, đọc `N = uint16_be(vault[9:11])` (= `66`), nhảy tới offset `0x50 + N * 0x61` (`6482`) lấy `IV` (`"L3M0N_PRIVATEIV!"`), độ dài ciphertext (`64`) và ciphertext.
   - Tính `aes_key = SHA256(priv_key_32B)`, giải mã AES-256-CBC, kiểm tra prefix `"PP-STAGE2\x00"` (10 byte), rồi XOR phần còn lại với `SHA256(aes_key || "PrivateProperty stage two")`.
2. `gcry_ecc_ecdsa_generate_nonce` (`0x2a90`):
   - Khởi tạo `state` 40-bit từ 5 byte `/dev/urandom`, cập nhật bằng LCG 40-bit (`state = (state * 0x5851f42d4c957f2d + 0x14057b7ef767814f) & 0xffffffffff`).
   - Zero-fill toàn bộ buffer nonce 32 byte, sau đó chỉ ghi 5 byte `state` vào `nonce[5..9]` (little-endian).
   - ⇒ `k_i` luôn có dạng `u_i · 2^176` với `0 <= u_i < 2^40`.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
- 🎯 **Ý đồ cốt lõi**: Kết hợp kỹ năng Reverse nhiều tầng (PNG container → Android DEX/JNI → x86-64/ARM64 assembly) với mật mã ứng dụng (ECDSA Hidden Number Problem khi 216 bit nonce bằng 0, gợi ý qua tiêu đề *"Private Property"* / *"State Property!?"* và tên hàm `gcry_ecc_ecdsa_generate_nonce`).
- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - 3 chunk `pPxA` decoy lặp lại block 32 byte khiến dễ tưởng nhầm ECB mode hoặc giải mã sai chunk.
  - 6 trong 66 chữ ký trong `vault.bin` đánh dấu `flag = 0x00` (không dùng nonce lỗi từ LCG) để bẫy ai lấy nhầm các chữ ký cuối đưa vào ma trận LLL.
  - Anti-debug `TracerPid` khiến việc attach `gdb`/`frida` vào `decryptVault` trả về null im lặng.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Unfilter scanline PNG, tính `key = SHA256(IHDR + pixels)`, tách 3 chunk `pPxA` thật, XOR toàn stream và zlib-inflate lấy `assets/vault.bin`.
2. **Bước 2**: Parse `vault.bin`:
   - `16..6418`: 66 record × 97 byte = `[flag(1B), z(32B), r(32B), s(32B)]`
   - `6418..6482`: Public key `Q = (Qx, Qy)` trên `secp256k1`
3. **Bước 3**: Chọn `m = 8` record có `flag == 0x01`. Từ phương trình ECDSA `s_i · k_i ≡ z_i + r_i · d (mod n)` với `k_i = u_i · 2^176`:
   $$u_i \equiv a_i + b_i d \pmod n, \quad 0 \le u_i < 2^{40}$$
   Dựng ma trận Kannan embedding kích thước `(m+2) × (m+2)` và chạy LLL để tìm vector ngắn chứa `d`, kiểm chứng `d · G == Q`.
4. **Bước 4**: Dùng `d = 0x03d7f8a1c9e2b4d6a8f0e1c2d3b4a5f6e7d8c9b0a1f2e3d4c5b6a7f8e9d0c1b2` chạy lại quy trình giải mã `decryptVault` (AES-256-CBC + XOR stage2) thu flag.

### 💻 PoC / Exploit Script Hoàn Chỉnh
Xem chi tiết tại [solve.py](./solve.py).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
L3m0n{ddc5ed8c4be290cedf8f2d2c631b5398}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật**: Khi ECDSA nonce bị zero-out một phần (cố định đầu/đuôi), ta chỉ cần nhân với nghịch đảo của lũy thừa 2 tương ứng `(2^176)^-1 mod n` để đưa về dạng chuẩn của Hidden Number Problem và giải bằng LLL.
- ⚠️ **Lưu ý**: Cần kiểm tra byte `flag` đầu mỗi record trong `vault.bin` (`0x01` vs `0x00`) vì 6 record cuối không dùng nonce yếu.
