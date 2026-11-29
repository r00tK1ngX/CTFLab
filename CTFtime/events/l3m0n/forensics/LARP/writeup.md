---
title: "LARP"
ctf_event: "l3m0n"
category: "forensics"
difficulty: "Hard"
points: 479
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "CHƯA LẤY ĐƯỢC (6/8 shard verified, payload chưa decrypt)"
tags: [forensics, stego, gif, aes]
---

# 🚩 [WRITEUP — ĐANG GIẢI] LARP (FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN

- **Mục tiêu**: từ `LARP.zip` (ZipCrypto, 9 file) → 8 shard 4 byte ẩn trong 8 GIF + payload
  "G1LD v2.0" trong `1.jpeg` → AES-256-CBC → flag.
- **Trạng thái**: 6/8 shard verified, **S3 (4.gif) và S7 (8.gif) chưa tìm ra**;
  payload chưa decrypt được (đã brute-force 2^32 cho S3 trên 17 cấu hình key, không khớp).
- **Điểm đã sửa so với lần trước**: S1 đúng là **`83e5b0fd`**, không phải `7c1a4f02`
  (bản XOR 0xff là tuỳ tiện — xem mục 02).

## 02. QUY ƯỚC STEGO CỦA TÁC GIẢ (đo được)

Grid ẩn luôn là **4 block × 8 span**, span = `W/8` px, **MSB ở span trái nhất**.
Bit `1` được vẽ bằng **màu marker `[25,25,25]`**:

| File | Kênh | Bằng chứng |
|---|---|---|
| 2.gif | strip **dưới canvas** (canvas 498x421, image 498x491), 4×15 hàng | ô 1 = index 175 = `[25,25,25]`; ô 0 = index 22 = `[235,235,235]` |
| 7.gif | 4×10 hàng (217..256) = **pixel transparent** (index 220) | `palette[220] = [25,25,25]` — **trùng màu marker** |

⇒ S1 = `83 e5 b0 fd`, S6 = `39 f4 7c 0b` (cùng một quy ước).
`9.gif` còn xác nhận chiều bit: frame bit0 = `0101…` = `0x55555555` = đúng decoy trong comment.

## 03. SÁU SHARD ĐÃ VERIFY

```
S1 2.gif  83e5b0fd   strip 4x15 dưới canvas (marker [25,25,25])
S2 3.gif  cb43a674   comment ext #2: 4 sub-block 1 byte
S4 5.gif  b460500f   Plain Text Extension sub-block
S5 6.gif  5a7c2e90   20 B sau trailer, zlib @ off 8
S6 7.gif  39f47c0b   transparent-index grid 4x10
S8 9.gif  b28f4061   32 frame delay, bit1 của (d-2000)/10
```

Order key (từ delay 8 frame đầu của 9.gif, sắp tăng dần):
**S4, S2, S6, S8, S1, S5, S7, S3**.

## 04. FORMAT "G1LD v2.0" (1.jpeg)

```
tail = 8f 47 31 4c 44 02 00 | 16-byte IV | 480-byte ct      (503 B sau EOI)
```
Ngoài ra `1.jpeg` còn **JPEG COM segment 1081 B** (entropy cao, không magic) — chưa giải thích được.

## 05. 8.gif — APP EXTENSION `GILDALCH2.0`

64 B = 4 block 16 B. Quan hệ đo được: `B_i[o] = B_0[o] XOR k_i` (o ≥ 1),
`k = {0x00, 0x0f, 0x58, 0xa6}`, byte 0 ngẫu nhiên; XOR cả 4 = `02 f1 f1 … f1`.

⇒ Đây là **khối decoy được sinh tổng hợp** (base 15 B XOR 1 byte), không phải ASCII
dưới *mọi* XOR 1 byte, không phải AES-ECB với key 1 byte, không phải key AES.

## 06. 4.gif — CÁC KÊNH ĐÃ LOẠI TRỪ

- Không có data sau trailer; canvas = image = 498x209 (không có hàng ẩn).
- Pixel = screenshot bị dither/JPEG-artifact: **không tồn tại** lưới 4×8/8×4/2×16 cell
  đồng nhất ≥97% ở mọi (y0, block-height); không có grid "tint" (đo mean của pixel nền theo cell).
- Palette 253 màu, sort giảm dần theo luminance (34 vi phạm) — `gifshuffle` cho rác;
  không khớp quy tắc cặp (luminance/RGB, mọi parity).
- LZW stream khớp **chính xác** encoder greedy chuẩn (255 code đầu) ⇒ không stego trong code.
- Đã thử: 190 ứng viên palette/LSB/pixel-anchor, 60 ứng viên text-hash, 7 ứng viên
  hình học text/dòng/interlace — không khớp key nào.

## 07. ĐÃ BRUTE-FORCE (2^32 mỗi cấu hình, C + AES-NI, filter 2 block printable)

| Layout | S7 | Kết quả |
|---|---|---|
| clock (S4,S2,S6,S8,S1,S5,S7,S3) | 44444444 | ✗ (chỉ false positive `d027ecbc`) |
| clock | 43986cb5, b5c1fa9f, 0f58a602 | ✗ |
| interpA (S5,S2,S8,S1,S6,S3,S7,S4) | 44444444 | ✗ (false positive `d0c039cd`) |
| ident / clock_desc | 44444444, 43986cb5 | ✗ |
| clock (S1 = bản XOR 0xff cũ) | 44444444, 43986cb5, 98685336 | ✗ |

Nghĩa là: **hoặc S3 không phải là brute-force được trong không gian 32 bit với S7 đã đoán**,
**hoặc cipher không phải AES-256-CBC**, **hoặc plaintext không phải ASCII**
(COM segment 1081 B cũng là một payload khả nghi).

## 08. VIỆC CÒN LẠI (để giải tiếp)

1. Tìm đúng kênh của `4.gif` (nghi vấn cao nhất: palette-order stego với rule tự chế của tác giả).
2. Tìm đúng kênh của `8.gif` (app ext là decoy ⇒ data nằm ở đâu?).
3. Xác định cipher thật của "G1LD v2.0" (có thể là custom stream cipher, không phải AES-CBC).
4. Giải thích JPEG COM segment 1081 B.
