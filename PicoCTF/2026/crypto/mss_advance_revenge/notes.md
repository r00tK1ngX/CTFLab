# MSS_ADVANCE Revenge — notes

```
Platform : picoCTF / CyLab Security Academy (library)
Event    : picoCTF 2026      Cat: Cryptography   400 pts    difficulty 3
Author   : Cayden (SuperBeetleGamer) Liao
Workdir  : ~/CTFLab/PicoCTF/2026/crypto/mss_advance_revenge
Status   : SOLVED  ->  flag.txt
```

## Đề bài
- Desc: "Last time we went easy on you. You'll never get the flag this time! chall.py output.txt"
- Hint: "What are lattices?"
- Files: `src/chall.py` (bản BTC, có `flag = b"academy{REDACTED}"`), `src/output.txt`.

## Định dạng output.txt THẬT (khác mọi giả định ban đầu)
```text
p = <số nguyên tố 1024-bit>
pairs = [(x, y), ...]                 # 20 cặp, KHÔNG phải key `shares`
enc_flag = ('<iv hex>', '<ct hex>')   # tuple, KHÔNG phải 1 chuỗi hex nối
```
- IV = 16 byte 0. CT = 64 byte = 4 block AES.
- **Cờ có wrapper `academy{...}`, KHÔNG phải `picoCTF{...}`.** (đọc `chall.py` là thấy ngay)

## Cơ chế
- Đa thức bậc 29 → 30 hệ số `coeffs[0..29]`.
- `MASTER_KEY = sha256(flag).digest()` → `coeffs[0]`; `coeffs[i] = sha256(coeffs[i-1])`.
  ⇒ **mọi hệ số đều 256-bit** (≈ p^(1/4) so với p 1024-bit).
- `eval_poly` = Horner: `total = 0; total = total*x + c`.
- Chỉ công bố **20 điểm** (thiếu 10) ⇒ underdetermined ⇒ Shamir/Lagrange chết.
- Flag: AES-256-CBC, key = `MASTER_KEY`, IV = 16 byte 0.

## Hướng tấn công (đã chạy, ~6s)
Hệ 20 phương trình / 30 ẩn trên GF(p) → vô số nghiệm, nhưng nghiệm thật **bị chặn**:

1. `A[i][j] = x_i^(29-j)`, `A·c ≡ y (mod p)`.
2. Mọi nghiệm = `c0 + L`, `L = {v : A·v ≡ 0 mod p}` sinh bởi `ker(A)` + `p·I_30`
   ⇒ dim 30, det = p^20.
3. **Kannan embedding**: thêm hàng `(c0 | 1)` ⇒ `(c_true | 1)` nằm trong lattice,
   norm ≈ 2^258 trong khi Gaussian heuristic ≈ 2^682.7 ⇒ gap ~2^424.
4. LLL (SageMath) → lấy hàng có toạ độ cuối ±1, `max|c_j| < 2^257`.
5. Verify: 20/20 điểm + chuỗi SHA-256 (29 mắt xích) + `sha256(flag) == c[0]`.
6. `AES-256-CBC(key=c[0], iv=0)` → unpad → flag.

## Số liệu instance của mình
- `c[0] = 9081261051931120038172353843726882688610440861293371760870268309920687921885`
- `flag = academy{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}`
- Pipeline: parse → sage LLL (30×30 + Kannan → 31×31) → verify → decrypt.

## Dead-end / bẫy (đừng lặp lại)
- ❌ Nội suy Lagrange / coi 20 điểm như Shamir → thiếu 10 bậc tự do.
- ❌ "Factor theorem / nested Horner": `Q_i(x) = Q_{i+1}(x)(x-X_{i+1}) + (Y_{i+1}-Y_i)/(X_{i+1}-X_i)` → vô dụng.
- ❌ Nhồi chuỗi SHA-256 vào z3/SMT như ràng buộc → nổ tổ hợp. Chuỗi hash **chỉ để verify**.
- ❌ Quên weight **p** ở hàng cuối lattice → vector tầm thường. Nhớ lật dấu khi hậu tố = −1.
- 🔴 **Lấy flag từ writeup public rồi nộp** → "Incorrect flag".
  Lý do kép: (a) artifact sinh **riêng cho từng user** (p/pairs/enc_flag khác nhau),
  (b) wrapper là `academy{}` chứ không phải `picoCTF{}`.
  Bài học: **tính nhất quán nội tại không chứng minh flag đúng cho mình** — `chall.py` phát
  công khai thì ai cũng tạo được bộ dữ liệu tự-khớp với FLAG tuỳ ý. Phải tự tải file của mình.
- 🛠️ Sage qua Docker (`-v $PWD:$PWD`, container uid ≠ host uid) ⇒ thư mục chứa script phải
  world-readable (`chmod 755`), và nên **in kết quả ra stdout** thay vì ghi file.
- 📁 `CTFtime/events/` chỉ dành cho giải có trên ctftime.org. picoCTF là platform ⇒
  `~/CTFLab/PicoCTF/<year>/<category>/<challenge>/`.

## Flag
`academy{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}`
