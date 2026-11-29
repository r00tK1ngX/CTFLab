---
title: "The Oracle's Lattice v2.0"
ctf_event: "L3m0nCTF 2026"
category: "crypto"
difficulty: "Medium"
points: 331
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643}"
tags: [crypto, lwe, lattice, prng, xorshift, null-space, brute-force]
---

# 🚩 [WRITEUP] The Oracle's Lattice v2.0 (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Vault dùng **LWE** thật (n=256, q=65537, m=265 sample, noise ±100) nên lattice reduction
> 256 chiều đúng là bất khả thi — nhưng noise được sinh bằng **XorShift32 với seed 30 bit**
> (`os.urandom(4) & 0x3FFFFFFF`). Vì `m > n`, ta có **9 quan hệ null-space** `yᵀA ≡ 0 (mod q)`
> cho phép **test từng seed cực rẻ** (258 phép XorShift + 2 dot-product), rồi brute 2^30 seed
> bằng C/OpenMP (~3 phút). Seed đúng ⇒ biết toàn bộ noise ⇒ giải hệ tuyến tính ⇒ flag.

- **Mục tiêu**: giải mã secret 256 byte (flag + padding `_`) trong `output.txt`.
- **Lỗ hổng chính**: PRNG phi mã hoá với **seed 30 bit** dùng cho noise; chất lượng lattice
  không còn ý nghĩa khi noise đoán được.
- **Kết quả**: seed `801158434`, flag `L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643}`
  (331 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage

```
src/challenge.py  2066 B   (server oracle + PRNG + LWE)
src/output.txt    468667 B (265 dòng "a = [...]" / "b = N", CRLF)
```

### B. Code có vấn đề

```python
FLAG = FLAG.ljust(256, b'_')      # secret là 256 BYTE (rất nhỏ so với q)
q = 65537

class XorShift32:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFF
    def next(self):
        self.state ^= (self.state << 13) & 0xFFFFFFFF
        self.state ^= (self.state >> 17) & 0xFFFFFFFF
        self.state ^= (self.state << 5)  & 0xFFFFFFFF
        return self.state
    def randint(self, a, b):
        return a + (self.next() % (b - a + 1))

self.seed = int.from_bytes(os.urandom(4), 'big') & 0x3FFFFFFF   # <-- 30 bit!
e = self.noise_gen.randint(-100, 100)
b = (sum(x*y for x, y in zip(a, self.secret)) + e) % q
```

Ba đặc điểm bị khai thác:

1. **Noise size cực nhỏ** so với q: `|e| ≤ 100`, `q = 65537` ⇒ nếu biết `e` thì bài toán chỉ
   còn là hệ tuyến tính.
2. **PRNG XorShift32** (tuyến tính trên GF(2), chu kỳ ngắn, không phải CSPRNG) với **seed 30 bit**
   ⇒ chỉ `2^30 ≈ 1.07e9` khả năng.
3. **m = 265 > n = 256** ⇒ 9 bậc tự do dư: tồn tại `y` với `yᵀA ≡ 0 (mod q)`; đó là **bộ lọc
   miễn phí** cho việc brute seed.

### C. Bộ lọc null-space (điểm cốt lõi)

```
A (265×256), b (265).  y ∈ Z_q^265 : yᵀ A ≡ 0 (mod q)  (dim = 265 − 256 = 9)
Nếu e đúng:  yᵀ(b − e) = yᵀ(A s) + yᵀ e − yᵀ e ≡ 0 (mod q)
```
⇒ test seed: sinh 258 noise đầu → kiểm 2 quan hệ (2 vector y). Xác suất một seed sai lọt cả
2 quan hệ là `1/q² ≈ 2.3e-10`, nên với 2^30 seed gần như chỉ có 1 hit (thực tế: đúng 1).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Dựng một instance LWE **trông đáng sợ** (n=256, q nguyên tố Fermat 65537, 265 sample,
    noise "Gaussian-ish" ±100) và tuyên bố "LLL/BKZ sẽ fail" — điều này **đúng**, nên người chơi
    phải đi tìm lỗi phi-toán-học.
  - Manh mối nằm ở đúng một câu: *"their highly optimized PRNG implementation might have cut
    some corners for the sake of speed"* → XorShift32 + seed 30 bit.
  - Tác giả chọn `m = 265 > n = 256` (dư 9 sample) — hoặc để "trông tự nhiên", hoặc vô tình tạo
    ra bộ lọc null-space cực mạnh. Đây là chi tiết quyết định tốc độ solve.
  - Secret = **byte** (0..255) chứ không phải phần tử mod q ngẫu nhiên: đây là "tell" để xác
    nhận nghiệm đúng (mọi byte ≤ 255 và đọc ra chữ).

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. Lao vào **LLL/BKZ/flatter** với lattice 256–522 chiều: đúng như mô tả, vô vọng trong thời
     gian thi; kể cả có ra vector ngắn cũng khó nhận diện đúng secret.
  2. Brute 2^30 seed nhưng **thử giải hệ 256×256 cho mỗi seed** ⇒ bất khả thi
     (2^30 × 256³ phép toán). Phải tìm bộ lọc rẻ trước.
  3. Tưởng noise là "Gaussian ±100" nên thử các attack thống kê/dual — không cần thiết.
  4. Parse sai vì file CRLF (`\r\n`) ⇒ 0 sample, tưởng file hỏng.
  5. Quên XorShift cần **mask 32-bit** sau mỗi phép và `>>` phải là logical shift ⇒ test seed
     đúng cũng fail.

- ⚡ **Intended vs Unintended**:
  - **Intended**: nhận ra PRNG yếu → brute seed 2^30 (kèm bộ lọc bất kỳ đủ rẻ).
  - **Unintended (đường mình đi)**: dùng **null-space relation** của phần dư `m − n = 9` để
    biến việc brute thành O(1) phép test/seed — nhanh hơn nhiều so với "giải hệ mỗi seed" hay
    "so plaintext printable mỗi seed". Đây vẫn là cùng hướng intended, chỉ khác bộ lọc.
  - **Unintended khác**: nếu secret được biết trước vài byte (`L3m0n{`), có thể lọc bằng cách
    kiểm tra tính chia hết của `b_i − Σ_{j<6} A_ij s_j` với ma trận con — tương đương null-space
    nhưng chậm hơn (null space của ma trận con lớn hơn ⇒ brute test cũng đắt hơn).

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Parse** 265 cặp `(a, b)` (regex chịu `\r?\n`).
2. **Dựng A (265×256), b**; `q = 65537`.
3. **Tính null space của Aᵀ** (Gauss–Jordan mod q, 256×265): được 9 vector y; verify
   `yᵀA ≡ 0 (mod q)` cho vài cột.
4. **Sinh bộ lọc**: lấy 258 sample + 2 vector y → file nhị phân `filter.bin`
   (header `q, M, K`, rồi `b[0..257]`, rồi 2×`y[0..257]`).
5. **Brute seed** (`seedscan.c`, OpenMP):
   ```c
   for (seed = 0; seed < 2^30; seed++) {
       x = seed ? seed : 1;
       for (i = 0; i < 258; i++) {
           x ^= x<<13; x ^= x>>17; x ^= x<<5;
           e = x % 201 - 100;
           acc0 += y0[i]*(b[i]-e);  acc1 += y1[i]*(b[i]-e);
       }
       if (acc0 % q == 0 && acc1 % q == 0) HIT(seed);
   }
   ```
   Kết quả: **duy nhất 1 seed = 801158434** (181 s wall / 16m58 user, 8 logical core).
6. **Khôi phục secret**: `e = XorShift32(801158434)[0..264]`,
   `t = (b − e) mod q`, giải `A s ≡ t (mod q)` bằng Gauss–Jordan 256×256.
7. **Kiểm tra**: 265/265 sample khớp lại; mọi byte `s ∈ [0,255]`; chuỗi đọc ra là
   `L3m0n{...}` + padding `_`.
8. **Nộp**: `POST /api/v1/challenges/attempt` + header `CSRF-Token` → `correct`, 331 TRP.

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/crypto/oracles_lattice_v2
python3 solve.py
# [*] 265 samples, n=256, q=65537
# [*] null space dim = 9  (m - n = 9)
# [*] brute force 2^30 seed (C/OpenMP) ...
# [*] ung vien seed: [801158434]
# [+] FLAG: L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643}
```
`solve.py` tự viết `filter.bin`, tự `gcc -O3 -march=native -fopenmp` file `seedscan.c` đi kèm,
chạy scanner, rồi giải hệ + verify. Thời gian end-to-end đo được: **3m33s**.

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643}
```

Bằng chứng:
```
seed  = 801158434 (0x2fc0b522)
secret= L3m0n{2d1bddb899ed4ed5f9ff16bd8038b643} + '_'*217
verify= 0/265 rows mismatching  (khớp toàn bộ sample)
submit-> {"status":"correct","l3mon":{"value":331,"solves":93}}  HTTP 200
```

---

## 06. KIẾN THỨC & BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - **Null-space filtering cho LWE khi m > n**: `yᵀA ≡ 0` ⇒ `yᵀ(b−e) ≡ 0`; biến bài brute seed
    từ "giải hệ mỗi lần" thành "2 dot-product mỗi lần". Đây là mẹo dùng lại được cho mọi bài
    "noise từ PRNG seed nhỏ + nhiều sample hơn dimension".
  - **XorShift32 là PRNG tuyến tính/không an toàn**; 30-bit seed ⇒ 2^30, brute được trong phút
    nếu có filter rẻ và C/OpenMP.
  - **Small secret** (byte) là "tell" xác nhận nghiệm: mọi byte ∈ [0,255] + đọc ra chữ.
- 🛠️ **Công cụ**: `gcc -O3 -march=native -fopenmp`; cộng đồng hay dùng `flatter`/`fpylll` cho
  LWE, nhưng ở đây C thuần + đại số tuyến tính nhanh hơn nhiều.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Cân nhắc LLL/BKZ 256 chiều — đúng là bẫy của đề.
  - Quên mask 32-bit / dùng `>>` số học trong XorShift.
  - Parse CRLF sai ⇒ 0 sample.
  - Đừng "tối ưu" bằng cách giảm số sample filter xuống dưới `n+2`: cần `m' > n` mới có null
    space; 258 là mức tối thiểu thực dụng (2 quan hệ).

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để**:
  - Noise của LWE **phải** lấy từ CSPRNG (`os.urandom`/`secrets`), không bao giờ từ PRNG tự chế
    (XorShift/LCG/MT). Nếu cần tái lập để test, dùng seed **≥ 128 bit** từ CSPRNG.
  - Không dùng seed 30 bit; không "tối ưu" bằng cách bỏ qua chất lượng ngẫu nhiên.
  - Với LWE triển khai thật: dùng parameter set chuẩn (Kyber/Dilithium), lấy noise từ
    CBD/centered binomial với CSPRNG, và **không** để lộ nhiều sample hơn cần thiết.
- 🔒 **Defense-in-depth**:
  - Giới hạn số sample trả về cho client (oracle trả 265 sample là quá nhiều; mỗi sample giảm
    entropy của secret).
  - Đừng trộn flag/secret vào dạng byte nhỏ — nhưng quan trọng hơn: coi mọi PRNG tự viết là
    "public algorithm, public weakness"; review bắt buộc với checklist CSPRNG.
  - Thêm rate-limit + audit cho oracle; coi việc "noise đoán được" là lỗi nghiêm trọng ngang
    với lộ key.
