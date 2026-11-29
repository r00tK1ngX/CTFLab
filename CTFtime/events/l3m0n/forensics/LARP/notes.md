# 📝 RECON NOTES: LARP (FORENSICS) — L3m0nCTF 2026

- **Challenge:** LARP (id 56, Forensics, 484 pts, 30 solves)
- **Desc:** "Our only doctrine is LARP!!" — author `sk1ng`
- **Workspace:** `/home/r00tK1ngX/CTFLab/CTFtime/events/l3m0n/forensics/LARP/`
- **Flag format:** `L3m0n{...}`

---

## 1. Vật liệu

`LARP.zip` (1,265,037 B) — ZipCrypto (password-protected), chứa 9 file: `1.jpeg` + `2..9.gif`.
Đã giải nén, CRC32 khớp 100% với central directory (xác nhận file nguyên bản, xem `crccheck`).

`1.jpeg` = 1080x574 meme Genghis Khan + **2 payload ẩn**:
| Vị trí | Kích thước | Nội dung |
|---|---|---|
| JPEG COM segment (offset 6) | 1081 B | entropy cao, không có magic |
| Sau EOI (offset 238411) | 503 B | `8f 47 31 4c 44 02 00` ("G1LD" v2.0) + IV 16 B + **480 B ciphertext** |

```
tail = 8f 47 31 4c 44 02 00 | 87bef2f3b4eb696938dfc25cd9c1870a | 480 B ct
       \______ header _____/  \____________ IV ______________/
```

## 2. Quy ước stego của tác giả (ĐÃ ĐO ĐƯỢC, không đoán)

Grid ẩn = **4 block × 8 span**; mỗi span rộng `W/8` px; mỗi block = 1 byte, **MSB = span trái nhất**.
Ô "1" được vẽ bằng **màu marker `[25,25,25]`** (đây là mấu chốt!):

- `2.gif`: strip nằm **dưới canvas** (canvas 498x421, image 498x491), 4 block × 15 hàng.
  Ô 1 = index 175 = **[25,25,25]**; ô 0 = index 22 = [235,235,235].
  → bits `10000011 11100101 10110000 11111101` = **83 e5 b0 fd**  ✅
- `7.gif`: cùng marker `[25,25,25]` nhưng ở dạng **pixel transparent** (GCE transparency ON, index 220),
  4 block × 10 hàng ở hàng 217..256.
  → **39 f4 7c 0b** ✅

⚠️ **Sửa lỗi của session trước:** S1 KHÔNG phải `7c1a4f02` (đó là bản XOR 0xff tuỳ tiện).
Marker=1 ⇒ **S1 = 83e5b0fd**.

## 3. Bảng 8 shard

| # | File | Kênh | Giá trị | Trạng thái |
|---|---|---|---|---|
| S1 | 2.gif | strip ngay dưới canvas (4×15) | `83e5b0fd` | ✅ verified |
| S2 | 3.gif | comment ext #2, 4 sub-block 1 byte | `cb43a674` | ✅ verified |
| S3 | 4.gif | ??? | ??? | ❌ |
| S4 | 5.gif | Plain Text Extension sub-block | `b460500f` | ✅ verified |
| S5 | 6.gif | 20 B sau trailer, zlib @ off 8 | `5a7c2e90` | ✅ verified |
| S6 | 7.gif | transparent-index grid (4×10) | `39f47c0b` | ✅ verified |
| S7 | 8.gif | App Ext `GILDALCH2.0` (4 block 16 B) | ??? | ❌ |
| S8 | 9.gif | 32 frame delay, bit1 của `(d-2000)/10` | `b28f4061` | ✅ verified |

Chuỗi decoy trong comment: `deadbeef, 00000000, ffffffff, 11111111, 22222222, 33333333, 44444444, 55555555`.
`9.gif` frame bit0 = `0101...` = **0x55555555** ⇒ bit0 đúng là "lie" channel, bit1 là data ⇒ xác nhận quy ước MSB-first.

## 4. Hoán vị thứ tự key

`9.gif` comment: "The Clock ticks a lie: order 1 2 3 4 5 6 7 8."
Delay 8 frame đầu: `[600,540,660,520,620,560,640,580]` (frame i = S(i+1)).
Sắp tăng dần ⇒ **order = S4,S2,S6,S8,S1,S5,S7,S3**.

## 5. 8.gif App Extension (payload 64 B)

`21 FF 0B "GILDALCH2.0"` + `4 × (0x10 + 16 B)`:
```
43 67 5c 39 16 f3 a8 85 62 5f 34 11 ce ab 80 7d
98 68 53 36 19 fc a7 8a 6d 50 3b 1e c1 a4 8f 72
6c 3f 04 61 4e ab f0 dd 3a 07 6c 49 96 f3 d8 25
b5 c1 fa 9f b0 55 0e 23 c4 f9 92 b7 68 0d 26 db
```
**Cấu trúc đo được:** `B_i[o] = B_0[o] XOR k_i` với `o ≥ 1`, `k = {00, 0f, 58, a6}`, riêng byte 0 ngẫu nhiên.
XOR cả 4 block = `02 f1 f1 ... f1`. ⇒ đây là **decoy tổng hợp** (base 15 B XOR 1 byte key), không mang ASCII dưới mọi XOR 1 byte.

## 6. 4.gif — đã loại trừ những gì

- Không có data sau trailer, không có extra rows (canvas = image = 498x209).
- Pixel là **ảnh screenshot bị dither/JPEG artifact** (124+ màu trong vùng phẳng, autocorr lag-2 +0.14) ⇒ không có grid phẳng, không có grid tint.
- Quét toàn bộ: không tồn tại lưới 4×8 / 8×4 / 2×16 cell đồng nhất (≥97%) ở bất kỳ (y0, block height) nào.
- Palette 253 màu, sort giảm dần theo luminance (34 vi phạm) — không phải sort theo key đơn giản nào, không khớp quy tắc cặp/gifshuffle (đã chạy `gifshuffle` → rác).
- LZW stream khớp **chính xác** với encoder greedy chuẩn (255 code đầu trùng) ⇒ không có stego trong code stream.
- Mọi phép thử palette/comment/LSB/pixel-anchor với 190 ứng viên × S7-candidates đều fail.

## 7. Chưa xong

- S3 (4.gif) và S7 (8.gif).
- Cipher: giả định **AES-256-CBC**, key = 8 shard × 4 B theo order clock, IV = field 16 B.
  Đã brute-force **toàn bộ 2^32** giá trị S3 với S7 ∈ {44444444, 43986cb5} ⇒ **không có key** cho plaintext ASCII
  (chỉ gặp false positive `S3=d027ecbc`, `S3=c219bebd` — decrypt full cho ra rác).
