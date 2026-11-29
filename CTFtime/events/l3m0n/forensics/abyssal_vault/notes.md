# 📝 RECON NOTES: abyssal_vault (FORENSICS) — L3m0nCTF 2026

## 0. Nguồn
- Challenge id **79**, `Abyssal Vault`, Forensics (Steganography, Medium/Hard), by **master**.
- Dynamic TRP: 500 → 331 lúc đang làm (93 solves). **CHƯA GIẢI ĐƯỢC** tại thời điểm ghi notes.
- File: `src/player.zip` (621,263 B) → `public/challenge.png` (620,227 B) + `public/description.txt`.
- Sticky note trong brief **và** trong description.txt: `"2, 3, 3, 4, 5, 6"`.

## 1. Triage file
```
challenge.png : PNG 1200x896, 8-bit GRAYSCALE (color type 0), non-interlaced
chunks        : IHDR + 10x IDAT (65536 x9 + 30238) + IEND — KHÔNG có chunk phụ (tEXt/eXIf/zTXt)
CRC           : cả 12 chunk đều ĐÚNG (không giấu dữ liệu ở CRC), 0 byte sau IEND
IDAT          : zlib 78 9C, deflate dynamic Huffman; giải nén = 1,076,096 B = đúng (1200+1)*896
zip           : 3 entry (public/, challenge.png, description.txt), không comment, không mã hoá
```
Ảnh là ảnh thiên nhiên (sinh vật phát quang, san hô, jellyfish) — xem trực tiếp không thấy chữ,
không thấy watermark; gamma/khuếch đại tương phản (gamma 0.2, residual x8/x20/x40, high-pass,
std-map 8x8, speck-density map) **không** lộ text.

## 2. Những gì ĐÃ THỬ và ĐỀU THẤT BẠI
Tất cả đều search toàn bộ stream ở **mọi bit-offset**, cả 2 chiều packing (MSB/LSB-first), cả
bit-inverted, và trên 4 nguồn dữ liệu: pixel values, raw IDAT sau giải nén, IDAT compressed,
toàn bộ file PNG.

| Nhóm | Biến thể đã thử | Kết quả |
|---|---|---|
| Bit plane đơn | plane 0..7, row/col/snake/reverse/dihedral (8 phép), trên 4 nguồn | 0 hit |
| n LSB/pixel | n=1..6, per-pixel interleaved + plane-major, msb/lsb trong pixel | 0 hit |
| Cyclic plane (note) | bit index = [2,3,3,4,5,6][i%6] (+6 offset, 1-indexed, 7−L, msb-anchored) | 0 hit |
| Cyclic depth (note) | n = [2,3,3,4,5,6][i%6] bits/pixel, msb/lsb within, 6 offsets | 0 hit |
| Band/strip | 6 band ngang 200px / 6 dải dọc 149px; band j = plane L[j]; band j = L[j] LSB/px; strip/row/col-major | 0 hit |
| Row/col cycle | plane = L[row%6] cho cả hàng; plane = L[x%6] cho cả cột | 0 hit |
| Stride/route | bước nhảy L, L±1, cumulative L, stride cố định 2..23345, abs positions 2..6 | 0 hit |
| Grouping | gom nhóm 2,3,3,4,5,6 → majority/parity/first/last trên plane 0..7 | 0 hit |
| XOR subsets | **toàn bộ 255 tập con** 8 plane (XOR), + AND/OR từng cặp | 0 hit |
| Share combine | XOR/ADD byte-level mọi tổ hợp 2..6 plane | 0 hit |
| Derived | hiệu/xor/tổng 2 pixel kề, |diff|, so sánh gt/lt/eq/parity theo stride 1..6 | 0 hit |
| Encodings | decode base64 / base32 / hex của mọi stream; DNA (2-bit→ACGT, codon+32, base4) | 0 hit |
| Nén | dò zlib header ở **mọi** offset của mọi stream → inflate + check text | 0 hit |
| PRNG selection | seed 233456 / "233456" / "2,3,3,4,5,6": random.sample, randrange, numpy permutation/randint, 3 LCG | 0 hit |
| Rotation | ROR/ROL từng byte theo L[i%6] (12 biến thể) | 0 hit |
| Simple mask | XOR/ADD/SUB hằng 0..255 cho plane 0..3 | 0 hit |
| Columnar transposition | key ranks [2,3,3,4,5,6] trên bitstream plane 0..3 (2 chiều, 2 order) | 0 hit |
| Tool | `zsteg -a`, `stegoveritas` (bit planes + transforms), **OpenStego 0.8.6** pass 233456 / "2,3,3,4,5,6" | 0 hit |
| Khác | FFT peaks, duplicate 4x4/8x8 block, filter-type decode (3-bit), edge-row/col LSB | 0 hit |

**Kết luận đo được:** không bit plane nào bị LSB-replacement đồng loạt (PoV chi²/bins =
63; 164; 754; 2034 cho plane 0..3 ⇒ histogram pair KHÔNG bị san bằng), và không stream nào
chứa text/hex/base64/zip/png/gzip/zlib ở bất kỳ offset nào, kể cả khi đảo bit, đảo chiều.

⇒ Payload **không** ở low-bit theo sơ đồ thông thường, **không** phải chữ visible, **không**
phải metadata/chunk/CRC/zlib artifact.

## 2b. Các họ MỚI đã thử thêm (vẫn 0 hit)

- **Tile 3×2 (400×448)**: 6 tile, tile thứ i đọc L[i] LSB/pixel (msb/lsb within), mọi thứ tự
  tile (row-major, col-major, đảo, sort theo depth) + tile dùng depth đồng nhất 1..3.
- **Chunk theo plane**: flag 23 byte chia 6 chunk dài 2,3,3,4,5,6 byte, mỗi chunk lấy từ plane
  khác nhau (base 0..5), mọi start offset (0/8/16/32/64 px), cả 2 chiều bit.
- **Traversal lạ**: zigzag (JPEG-style), Morton/Z-order, spiral — plane 0..3, cả chiều đảo.
- **Block-mean**: mean của block (2×3, 3×3, 3×4, 4×5, 5×6, 8×8, 16×16, 50×56, 100×112) → LSB
  của mean và bit phần lẻ (`frac>0.5`).
- **Tổ hợp plane**: majority / any / all / parity trên các tập {2,3,3,4,5,6}, {2,3,4,5,6},
  {2,3,4}, {3,4,5,6}, {1..6}.
- **Ánh xạ 1-indexed từ MSB**: `8−L` = [6,5,5,4,3,2]; cùng `7−L`, `L−1`.
- **Thư viện `stegano`**: `lsb.reveal` với generator None / eratosthenes / fibonacci / fermat
  → `IndexError: image index out of range` (không có payload theo format của lib).
- **Group width = depth = L** theo cột và theo hàng (group 2,3,3,4,5,6 px → đọc đúng số LSB đó).
- **Tool**: OpenStego 0.8.6 (pass 233456 / "2,3,3,4,5,6" / 233456789) → "invalid password".
- Ảnh chỉ giữ bit thấp (`a&0x3F`, `a>>2&0x1F`, `a&0x1F`, `a&0x0F`) xem bằng mắt → không có text.

## 3. Giả thuyết còn mở (ưu tiên lần sau)
1. **Ngữ nghĩa riêng của "2, 3, 3, 4, 5, 6"**: có thể là *depth cho 6 vùng ảnh không đều*,
   *toạ độ (x,y) vùng payload*, hoặc *key cho permutation vị trí pixel* ⇒ cần generator.
2. Payload ở **higher bit** trong vùng nhỏ ⇒ chỉ thấy khi **diff với ảnh gốc** (reverse image
   search "bioluminescent abyss" rồi so sánh) — hướng OSINT **chưa thử**.
3. Payload **đã mã hoá** bằng key từ note (AES/ChaCha) ⇒ vô hình với mọi phép dò plaintext.
4. Cần tool riêng: SilentEye / OpenPuff / Stegosuite / custom LSB generator.
5. Sum của note = 23 = đúng độ dài flag chuẩn `L3m0n{`+16 hex+`}` — có thể là gợi ý về
   *cấu trúc* payload (23 ký tự) chứ không phải về vị trí bit; hướng này chưa khai thác được.

## 4. Bài học
- Hint dạng *dãy số*: phải xác định **dãy số mô tả cái gì** (depth? plane? stride? route? key?)
  trước khi brute; brute *cách dùng* mà sai *ngữ nghĩa* thì vô ích.
- Chạy **PoV chi² theo từng plane** để loại nhanh giả thuyết LSB-replacement trước khi brute.
- Bộ ba nên chạy đầu tiên với PNG: `zsteg -a`, `stegoveritas`, OpenStego extract.
