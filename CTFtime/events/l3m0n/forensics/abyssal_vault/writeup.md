---
title: "Abyssal Vault"
ctf_event: "L3m0nCTF 2026"
category: "forensics"
difficulty: "Medium/Hard"
points: 0
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "UNSOLVED"
status: "BLOCKED — analysis complete, hidden scheme not identified"
tags: [forensics, stego, png, post-mortem]
---

# 🚩 [POST-MORTEM] Abyssal Vault (FORENSICS) — CHƯA GIẢI ĐƯỢC

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> `player.zip` → `public/challenge.png` (PNG 1200×896, **8-bit grayscale**, 620,227 B) +
> `description.txt`. Hint duy nhất: sticky note **"2, 3, 3, 4, 5, 6"**.
> Đã triage sạch (chunk, CRC, zlib, zip), đã brute **hàng chục nghìn** biến thể extraction
> chuẩn (bit planes, n-LSB, cyclic plane/depth theo hint, band, stride, XOR subsets, encoding,
> PRNG selection, tools…) — **0 hit**. Payload **không** nằm ở low-bit theo bất kỳ sơ đồ phổ
> thông nào; cần thêm thông tin (hint/author) hoặc hướng diff-với-ảnh-gốc.

- **Mục tiêu**: tìm flag `L3m0n{...}` giấu trong ảnh.
- **Trạng thái**: **BLOCKED** — chưa có flag, không đoán bừa.
- **Giá trị công việc**: bản đồ loại trừ (dưới đây) + harness `solve.py` để test lại ngay khi
  có hint.

---

## 02. TRINH SÁT & MỔ XẺ (RECON & STRUCTURAL ANALYSIS)

### A. Triage file — sạch, không có "container" ẩn

```bash
unzip -l player.zip        # public/ , public/challenge.png , public/description.txt
file challenge.png         # PNG 1200x896, 8-bit grayscale, non-interlaced
exiftool                   # không metadata, không ICC/XMP
binwalk                    # chỉ PNG + zlib, KHÔNG có file nhúng
```

| Kiểm tra | Kết quả | Ý nghĩa |
|---|---|---|
| Chunk list | IHDR + **10×IDAT** + IEND | không tEXt/zTXt/eXIf/iTXt ⇒ không metadata stego |
| CRC 12 chunk | **tất cả ĐÚNG** | không giấu dữ liệu ở CRC |
| Sau IEND | **0 byte** | không file appended |
| IDAT giải nén | 1,076,096 B = (1200+1)×896 | đúng kích thước pixel, không dữ liệu thừa |
| zlib header | 78 9C, dynamic Huffman | nén bình thường (PIL), không deflate-stego lộ thiên |
| zip | 3 entry, không comment, không mã hoá | không giấu trong metadata zip |

### B. Phân tích ảnh

- Ảnh là ảnh thiên nhiên (san hô, sứa, cá phát quang), nhìn bằng mắt **không có chữ/watermark**.
- Đã thử mọi cách "hiện hình": gamma 0.2/0.35, residual sau median ×8/×20/×40, high-pass,
  std-map 8×8 & 64×64, speck-density map, FFT magnitude → **không lộ text/shape**.
- PoV chi-square theo từng plane (dấu hiệu LSB-replacement):
  `chi²/bins = 63 / 164 / 754 / 2034` cho plane 0..3 ⇒ histogram pair **không** bị san bằng
  ⇒ **không** có LSB-replacement đồng loạt trên toàn ảnh (payload nếu có chỉ ở vùng nhỏ hoặc ở
  bit cao hơn).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (AUTHOR MINDSET — GIẢ THUYẾT)

- 🎯 Hint "2, 3, 3, 4, 5, 6" gần như chắc chắn mô tả **quy ước đọc bit** (depth/plane/stride/
  route) chứ không phải password — vì bài cho ảnh tĩnh, không có tool/format nào được nêu.
- Con số **tổng = 23** trùng đúng độ dài flag chuẩn `L3m0n{` + 16 hex + `}` ⇒ có thể là gợi ý
  *cấu trúc* (23 ký tự) hoặc *số pixel/bit dùng cho mỗi ký tự*.
- 6 số ⇒ 6 **lớp/kênh** (multi-layer) chứ không phải 1 plane đơn. Đây là điểm mình chưa map
  được sang một sơ đồ cụ thể.
- 🕳️ Bẫy: (a) ảnh "đẹp" khiến người chơi chỉ thử LSB đơn giản rồi bỏ; (b) PoV không equalized
  ⇒ dễ kết luận sai là "ảnh gốc, không giấu gì"; (c) hint dạng dãy số dễ bị hiểu thành password.

---

## 04. NHỮNG GÌ ĐÃ THỬ (TOÀN BỘ ĐỀU 0 HIT)

Search **toàn stream, mọi bit-offset 0..7, cả MSB/LSB packing, cả bit-inverted**, trên 4 nguồn:
pixel values, raw IDAT (sau inflate), IDAT nén, toàn file PNG.

1. Bit plane đơn 0..7 × 4 traversal (row, row-reverse, column, snake) × 8 phép dihedral.
2. n LSB/pixel (n=1..6) × interleaved / plane-major × 2 chiều bit.
3. **Cyclic plane** = `[2,3,3,4,5,6][i%6]` (6 offset, 1-indexed, `7−L`, msb-anchored).
4. **Cyclic depth** = n bits/pixel theo `[2,3,3,4,5,6][i%6]` (6 offset × msb/lsb within).
5. Band 6×200px: band j dùng plane L[j] / L[j] LSB per pixel (row & col & strip-major);
   dải dọc 6×149px tương tự.
6. Cycle theo hàng/cột: plane = L[y%6] / L[x%6].
7. Stride/route: bước nhảy L, L±1, cumulative-L, stride cố định 2..23345, abs positions 2..6.
8. Grouping 2,3,3,4,5,6 → majority / parity / first / last (plane 0..7).
9. **Toàn bộ 255 tập con XOR** của 8 plane + AND/OR từng cặp + tổ hợp share XOR/ADD byte-level.
10. Derived: hiệu/xor/tổng 2 pixel kề, |diff|, so sánh gt/lt/eq/parity (stride 1..6).
11. Encodings: base64 / base32 / hex / DNA(2-bit→ACGT, codon+32, base4) trên mọi stream ứng viên;
    group 6-bit → base64 alphabet rồi decode.
12. Nén: dò zlib header ở **mọi** offset của mọi stream → inflate → check flag/printable.
13. PRNG selection: seed `233456` / `"233456"` / `"2,3,3,4,5,6"` với `random.sample`,
    `randrange`, numpy `permutation`/`randint`, 3 LCG phổ biến.
14. ROR/ROL từng byte payload theo `L[i%6]` (12 biến thể) + XOR/ADD/SUB hằng 0..255.
15. Columnar transposition key ranks `[2,3,3,4,5,6]` trên bitstream (2 chiều, 2 order).
16. Tools: `zsteg -a`, `stegoveritas` (bit planes + transforms + bruteLSB), **OpenStego 0.8.6**
    extract với pass `233456`, `2,3,3,4,5,6`, `233456789`.
17. Khác: FFT peaks, duplicate 4×4/8×8 block, filter-type decode (3-bit), edge row/col LSB.

Harness tái lập: `./solve.py` (in `TONG SO HIT: 0`).

---

## 05. CHIẾN LỢI PHẨM (FLAG CAPTURE)

**Chưa có flag.** Không ghi flag giả vào `flag.txt`.

---

## 06. KIẾN THỨC & BÀI HỌC

- 🧠 **Kỹ thuật**: PoV chi² theo plane là **test loại trừ nhanh nhất** cho giả thuyết LSB —
  nên chạy trước khi brute hàng nghìn biến thể.
- 🛠️ **Công cụ**: thứ tự chuẩn cho PNG stego: `zsteg -a` → `stegoveritas` → OpenStego →
  brute có kiểm soát; `pngcheck -v`, kiểm CRC (mình đã kiểm: hợp lệ).
- ⚠️ **Sai lầm**: brute rất nhiều *cách dùng* dãy số khi chưa xác định *ngữ nghĩa* của dãy số;
  dành quá nhiều thời gian cho họ LSB trong khi PoV đã gợi ý "không phải LSB toàn ảnh".
- 🔭 **Hướng còn lại**: (1) reverse image search ảnh gốc rồi **diff** (payload có thể ở bit cao
  trong vùng nhỏ); (2) xin hint/author (Discord) về *ý nghĩa* của "2,3,3,4,5,6";
  (3) thử SilentEye/OpenPuff/Stegosuite; (4) kiểm tra khả năng payload đã mã hoá.

---

## 07. GÓC NHÌN PHÒNG THỦ (nếu là hệ thống thật)

- 🛡️ Stego "vô hình" không phải là bảo mật: mọi ảnh public đều có thể bị phân tích offline;
  đừng dựa vào obfuscation (hint dạng số) để bảo vệ dữ liệu.
- 🔒 Nếu cần giấu dữ liệu: dùng mã hoá chuẩn (AEAD) + key management, coi như dữ liệu **có thể
  bị phát hiện**; không nhúng secret vào ảnh phát hành công khai.
