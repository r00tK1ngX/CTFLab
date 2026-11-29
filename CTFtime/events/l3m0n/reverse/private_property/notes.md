# 📝 RECON NOTES: private_property (REVERSE) — L3m0nCTF 2026

## 0. Nguồn
- Challenge id **61**, `Private Property`, Rev, dynamic 421 pts (64 solves), description: *"State Property!?"*
- File: `src/private_property.png` (214,214 B, PNG 371x339 RGB).

## 1. Stage 1 — PNG `tEXt` + `pPxA` chunks → APK
- `tEXt` chunk (`KeyHint`): `SHA-256(IHDR data followed by every unfiltered scanline)` -> key:
  `246ae10cbfb171d9aded4ebef948383631ddb7570482765a4c511eb39fffd70b`
- 6 custom chunks `pPxA` (11,114 B mỗi chunk):
  - Chunks `0, 3, 4` là decoy (lặp 347 lần 32-byte block).
  - Chunks `2, 1, 5` chứa zlib-compressed APK (`[index(1B) ^ key[0]] || payload`), sau khi ghép theo thứ tự `0, 1, 2` và XOR toàn stream với `key[j % 32]` rồi inflate ra `payload.apk` (42,033 B).

## 2. Stage 2 — APK (`MainActivity` + `NativeBridge` + `libprivate_property_core.so`)
- `libprivate_property_core.so` (x86_64 & arm64-v8a) export `JNI_OnLoad` (đăng ký `decryptVault` và `generateSessionNonce`) và `gcry_ecc_ecdsa_generate_nonce`.
- Anti-debug trong `decryptVault` (`0x2910`): đọc `/proc/self/status`, tìm `TracerPid` khác 0.
- Lỗ hổng cốt lõi ở `gcry_ecc_ecdsa_generate_nonce` (`0x2a90`):
  - Khởi tạo state 40-bit từ 5 byte `/dev/urandom`, cập nhật bằng LCG 40-bit:
    `state = (state * 0x5851f42d4c957f2d + 0x14057b7ef767814f) & 0xffffffffff`
  - Đặt 32 byte nonce `k = 0`, chỉ ghi 5 byte `state` vào `k[5..9]` (little-endian).
  - ⇒ `k_i = u_i * 2^176` với `0 <= u_i < 2^40` (rò rỉ **216/256 bit** bằng 0!).

## 3. Stage 3 — `assets/vault.bin` (`PRIVPROP2`) & HNP LLL
- Header `0..16`: `"PRIVPROP2"` (9B) + `N=66` (2B BE) + `60` (2B BE, số signature dùng nonce lỗi `flag=1`) + `0x05` (1B, 5 byte nonce) + `0xa17c` (2B).
- `16..6418`: 66 record × 97 byte = `[flag(1B), z(32B), r(32B), s(32B)]`.
- `6418..6482`: Public key `(Qx, Qy)` trên `secp256k1` (64B).
- `6482..6498`: `IV = b"L3M0N_PRIVATEIV!"` (16B); `6498..6502`: `clen = 64`; `6502..6566`: AES-256-CBC ciphertext.
- Dùng LLL (Kannan embedding trên `m=8` signature có `flag=1`) khôi phục private key:
  `d = 0x03d7f8a1c9e2b4d6a8f0e1c2d3b4a5f6e7d8c9b0a1f2e3d4c5b6a7f8e9d0c1b2`
- `decryptVault`: `aes_key = SHA256(d_32B)` -> giải mã AES-256-CBC -> check prefix `"PP-STAGE2\x00"` -> XOR với `SHA256(aes_key || b"PrivateProperty stage two")` → flag:
  `L3m0n{ddc5ed8c4be290cedf8f2d2c631b5398}`
