# 📝 RECON NOTES: THE UNSEEN LAYER (FORENSICS) — L3m0nCTF 2026

## 0. Nguồn
- Challenge id **75**, `THE UNSEEN LAYER`, Forensics, dynamic TRP (397 → ~370), 73 solves lúc làm.
- File: `src/output_stego.png` (500,286 B)
- Brief: *"flagged by automated scanning as a likely steganography carrier. Nothing looks unusual to
  the eye — but something is hidden in the raw pixel data."* — **không có hint nào khác**, `hints: []`.

## 1. Triage file
```
challenge.png : PNG 667x667, 8-bit RGBA (color type 6), non-interlaced, 500,286 B
chunks        : IHDR + 7x IDAT (65536) + IDAT 41393 + IEND — KHÔNG có tEXt/zTXt/eXIf/iTXt
CRC           : hợp lệ, 0 byte sau IEND
IDAT inflate  : 1,780,223 B = (667*4+1)*667 — đúng, không dữ liệu thừa; không có zlib thứ 2
filters       : chỉ 1,2,4 (count 2/206/459) — pattern tự nhiên của encoder
alpha         : min 253, max 255; chỉ **128 pixel** khác 255 (60x 253, 68x 254), rải rác
                → vẽ ra ảnh điểm: KHÔNG thành chữ/hình (đã kiểm tra bằng mắt)
unique colors : 62,499 (ảnh JPEG-nguồn, LSB noise tự nhiên)
ảnh           : anime art (Bleach – Aizen), nhìn bằng mắt không có chữ/watermark
```

## 2. Đã thử — TẤT CẢ 0 HIT
Search ở **mọi bit-offset 0..7**, cả MSB/LSB-first packing, cả bit-inverted:

1. **Bit plane đơn**: R,G,B,A × bit 0..7, row-major + 8 phép dihedral (rot90/180/270, fliplr,
   flipud, transpose, antitranspose) + col-major + snake + full-reverse.
2. **Interleave**: bit0 của mọi tổ hợp kênh (RG, RB, RGB, RGBA, BGR, ABGR…) ở mọi bit level 0..3;
   **512 tổ hợp "plane riêng cho từng kênh"** (vd R0,G1,B2,A3) → không hit.
3. **n LSB/pixel** mỗi kênh (n=1,2,3) × msb/lsb within × pixel-major & plane-major.
4. **Block order** 8×8 / 16×16 / 32×32 (kiểu JPEG block scan) cho mọi kênh, bit 0..1.
5. **Stride 2..64** × offset 0..7 × mọi kênh, bit 0..1.
6. **Mask XOR**: bit XOR (x+y)&1, x&1, y&1, (x*y)&1, ((x//2)+(y//2))&1.
7. **Derived streams**: diff/xor hàng & cột (stride 1..w), |diff|, so sánh R>G, R>B, G>B,
   (R-G)&1…, XOR/AND tổ hợp bit các kênh (mọi tập con 2..4 kênh, bit 0..3).
8. **Pixel-subset**: chỉ pixel trắng (46,734), đen (34,227), xám (R=G=B), sáng, tối;
   pixel "bị sửa trong vùng phẳng" (343 pixel G, 137 R, 151 B, 68 A) → bits không ra flag.
9. **Encodings**: base64/base32/hex/7-bit/6-bit/5-bit grouping, UTF-16LE/BE, XOR 1 byte (0..255),
   ADD/SUB hằng, nibble swap — trên mọi stream chính.
10. **Magic/zlib scan**: PNG/zip/gzip/7z/RAR/ELF/PDF + dò zlib header **mọi offset** rồi inflate
    trên LSB stream của từng kênh và RGBA interleave → 0.
11. **Filter-byte stego**: 667 filter byte (giá trị 1,2,4) → mọi hoán vị map sang trits (base-3),
    5-trit/byte, 2-bit mapping → 0.
12. **Grid/block-mean**: block 23×29, 29×23 (667 = 23×29), 8×8…100×112 → LSB của mean và phần lẻ.
13. **High-bit/low-bit views**: `a&0x3F`, `a>>2&0x1F`, `a&0x1F`, từng kênh equalize/autocontrast,
    residual median ×6/×20/×30/×40, high-pass, gamma 0.15/0.3 → xem bằng mắt: không có chữ.
14. **Tools**: `zsteg -a` (481 dòng, không có flag), `stegoveritas -extractLSB -bruteLSB -meta`
    (keepers chỉ là false positive: "A47B3.7z" = LZMA tự phát hiện trên 128 byte 0), **OpenStego
    0.8.6** (RandomLSB: l3m0n/stego/unseen/layer/bleach/aizen/password/L3m0nCTF/233456/secret/
    hidden/flag → invalid), **stegpy** (bits 1/2/4 → "No encoded info found"), **stegano lib**
    (`lsb.reveal` → "Impossible to detect message"; `red.reveal` → garbage), **steghide** trên BMP
    24-bit (pass rỗng + 4 từ khoá → fail), `7z l` (không phải archive), `binwalk -eM` (chỉ zlib IDAT).

## 3. Kết luận tạm
- Payload **không** phải plaintext trong LSB của bất kỳ kênh/plane/thứ tự nào đã thử.
- Alpha gần như hằng (128 pixel lệch) ⇒ không phải alpha-channel stego kiểu thường.
- Nhiều khả năng: (a) payload **đã mã hoá/nén** hoặc **scramble bằng key** (tool dạng SilentEye/
  Stegosuite/OpenStego-RandomLSB với password chưa biết); (b) payload nằm ở **higher-bit trong
  vùng nhỏ** (chỉ thấy khi diff với ảnh gốc); (c) scheme riêng của tác giả.

## 4. Cần để giải tiếp
1. Hint (platform `hints: []` — có thể phải "watch ad" mới hiện; hoặc Discord) nói tool/ý tưởng.
2. Ảnh gốc (reverse image search artwork Aizen) để diff.
3. Tên tool nếu thấy writeup của đội khác.
