# 📝 RECON NOTES: oracles_lattice_v2 (CRYPTO) — L3m0nCTF 2026

## 0. Nguồn & truy cập
- Challenge id **69**, `The Oracle's Lattice v2.0`, Crypto, dynamic TRP (394 → 331 TRP lúc nộp),
  74 solves khi bắt đầu / 93 khi nộp.
- Files: `src/challenge.py` (2066 B), `src/output.txt` (468667 B — 265 cặp `(a, b)`).
- Lưu ý: slug board không suy ra được từ tên (`/board/the_oracles_lattice_v2_0` = 404). Lấy
  file trực tiếp từ `GET /api/v1/challenges/69` (mảng `files` có token), và nonce CSRF lấy từ
  **bất kỳ** trang `/board/<slug>` nào vì nonce là của session.

## 1. Bài toán
```python
q = 65537 ; n = 256 (len flag padded '_' -> 256)
class XorShift32:  state = seed & 0xFFFFFFFF (seed = os.urandom(4) & 0x3FFFFFFF -> 30 bit)
    next(): x ^= x<<13; x ^= x>>17; x ^= x<<5
    randint(a,b): a + (next() % (b-a+1))
# sample: a = [randbelow(q)]*256 ; e = noise_gen.randint(-100,100)
#         b = (sum(a_j * s_j) + e) % q
```
⇒ LWE n=256, m=265, q=65537, **noise ±100** sinh từ **XorShift32 seed 30 bit**.
Claim "256-dim → LLL/BKZ fail" là đúng, nhưng PRNG mới là lỗ.

## 2. Ý tưởng giải (không cần lattice reduction)
Vì `m = 265 > n = 256`, tồn tại **9 vector y ∈ Z_q^265** sao cho `yᵀA ≡ 0 (mod q)`
(null space của `Aᵀ`). Với noise đúng:

```
yᵀ(b − e) ≡ yᵀ A s ≡ 0 (mod q)
```
⇒ test một seed chỉ cần: sinh 258 noise đầu (258 bước XorShift) + 2 tổ hợp tuyến tính
(~516 phép nhân) → **test rẻ**, không đụng tới việc giải hệ 256 ẩn.

Các bước:
1. Parse 265 sample; dựng `A` (265×256), `b`.
2. Gauss-Jordan mod q trên `Aᵀ` (256×265) → 9 vector null space (mỗi vector 265 phần tử).
   Đã verify `yᵀA ≡ 0` cho mọi cột kiểm tra.
3. Brute `seed ∈ [0, 2^30)` bằng C + OpenMP: mỗi seed sinh 258 noise, kiểm 2 quan hệ;
   2 quan hệ ⇒ false positive ~ `1/q²` ⇒ gần như duy nhất.
4. Seed đúng → `e` biết → `t = (b − e) mod q` → giải `A s = t (mod q)` (Gauss-Jordan 256×256)
   → secret bytes → flag.

## 3. Kết quả
```
seed = 801158434 (0x2fc0b522)
secret = L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643} + '_'*217
flag   = L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643}
```
Kiểm chứng: với seed 801158434, cả **265/265** sample đều khớp (`0 rows mismatching`),
và 256/256 byte secret ∈ [0,255] ⇒ không phải nghiệm giả.

## 4. Hiệu năng đo được (máy 8 logical core, Ryzen 5 5600H)
```
benchmark 2^24 seed  : 48 s wall   (2m56 user)
full    2^30 seed    : 181 s wall  (16m58 user)  -> 1 hit
solve.py end-to-end  : 3m33 s
```
Tối ưu quan trọng: gộp vòng sinh noise + dot-product vào 1 vòng lặp; `acc % q` với `q=65537`
hằng số để compiler dùng multiply-shift; y hệ số < q và 258 số hạng ⇒ `int64` không tràn
(tối đa ~1.1e12).

## 5. Nộp & xác nhận (server-side)
```
POST /api/v1/challenges/attempt {"challenge_id":69,"submission":"L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643}"}
-> {"success":true,"data":{"status":"correct","message":"Correct",
    "l3mon":{"value":331,"solves":93,...}}}      HTTP 200
```

## 6. Bẫy / ghi chú
- Đừng đốt thời gian vào LLL/BKZ 256 chiều: đúng như mô tả, nó vô vọng; lỗ nằm ở PRNG.
- **Không** thể brute 2^30 rồi "thử giải hệ" mỗi seed (256³ mỗi lần) — phải tìm bộ lọc rẻ;
  null-space relation chính là bộ lọc đó.
- `randint(-100,100)` = `next() % 201 - 100`: phải mask 32-bit sau mỗi bước XorShift và dùng
  unsigned cho `>>`.
- Seed 0 bị class đổi thành state 1 ⇒ seed 0 và seed 1 cho cùng keystream.
- output.txt dùng CRLF: regex phải chịu `\r?\n`, nếu không sẽ parse được 0 sample.
