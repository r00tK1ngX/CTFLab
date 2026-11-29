---
title: "MSS_ADVANCE Revenge"
ctf_event: "picoCTF 2026"
platform: "picoCTF / CyLab Security Academy"
category: "crypto"
difficulty: "Hard"
points: 400
date: "2026-10-05"
operator: "r00tK1ngX"
flag: "academy{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}"
tags: [crypto, lattice, LLL, shamir, secret-sharing, kannan-embedding]
---

# 🚩 [WRITEUP] MSS_ADVANCE Revenge (CRYPTO)

```
┌─[ MISSION PROFILE ]──────────────────────────────────────────────┐
│ EVENT   : picoCTF 2026 (CyLab Security Academy)   PTS: 400       │
│ CAT     : Crypto (difficulty 3 / Hard)                           │
│ INTEL   : "Last time we went easy on you.                        │
│            You'll never get the flag this time!"                 │
│ HINT    : What are lattices?                                     │
│ ARTIFACT: chall.py , output.txt (p-1024, 20 pairs, enc_flag)     │
└──────────────────────────────────────────────────────────────────┘
```

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Đây là một scheme chia sẻ bí mật kiểu Shamir dùng đa thức bậc 29
> (30 hệ số) trên trường GF(p) với **p là số nguyên tố 1024-bit**. Bẫy nằm ở chỗ chỉ
> phát **20/30** điểm → hệ tuyến tính bị **underdetermined** (20 phương trình, 30 ẩn)
> nên nội suy Lagrange thường *chết*. Nhưng mọi hệ số đều là digest SHA-256 (**256-bit**),
> tức **cực nhỏ so với p ≈ 2^1024** (cỡ ~p^(1/4)). Nghiệm thật có **biên (bounded)** →
> đây là bài toán **vector ngắn trên lattice** → phá bằng **LLL + Kannan embedding**.
>
> **Điểm chốt**: hệ phương trình có vô số nghiệm, nhưng chỉ có *một* nghiệm mà mọi toạ độ
> đều ≤ 2^256. Lattice reduction tìm ra nó.

- **Mục tiêu**: `MASTER_KEY = c[0]` = SHA256(flag) → giải AES-256-CBC để lấy flag.
- **Lỗ hổng chính**: hệ số bị chặn (bounded) trong khi modulus 1024-bit → hidden
  small solution của một hệ tuyến tính mod p.

```
        ┌──────────── COEFFICIENT CHAIN ────────────┐
   flag ─┤ SHA256 ├─▶ c0 ─┤ SHA256 ├─▶ c1 ─▶ ... ─▶ c29
        └──────────┘      └──────────┘
              │
              └── MASTER_KEY (32B) ──▶ AES-256-CBC(flag)
```

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu
```bash
$ ls src/
chall.py   output.txt
$ cat src/output.txt
p = 150041767740270511258667154616262465271027402864957285535609638879298553844... (1024-bit)
pairs = [(14582872784538864023146..., 974091188765611236477953...), ... ]  # 20 cap (x, y)
enc_flag = ('00000000000000000000000000000000', '7399f411f4743f343c3161b3dede...')
```
`output.txt` chứa: `p` (1024-bit), **20** cặp `(x_i, y_i)`, và `enc_flag` là **tuple**
`(iv_hex, ct_hex)` với IV = 16 byte 0, CT = 64 byte (4 block AES).

### B. Mổ Xẻ Điểm Gãy Logic
```python
# src/chall.py   (nguyen ban)
flag = b"academy{REDACTED}"

p = getPrime(1024)                                    # modulus : 1024-bit
def eval_poly(x, coeffs):                             # Horner
	total = 0
	for i in range(len(coeffs)):
		total *= x
		total += coeffs[i]
	return total % p

MASTER_KEY = hashlib.sha256(flag).digest()            # c0 : 256-bit
coeffs = [bytes_to_long(MASTER_KEY)]
for i in range(29):                                   # moi c_i : 256-bit
	co = hashlib.sha256(long_to_bytes(coeffs[-1])).digest()
	coeffs.append(bytes_to_long(co))

pairs = []
for i in range(20):                                   # ❗ CHI 20 diem, thieu 10
	x = random.randint(0, p)
	pairs.append((x, eval_poly(x, coeffs)))

def encrypt_flag(flag):
	iv = b"\x00"*16
	return iv.hex(), AES.new(MASTER_KEY, AES.MODE_CBC, iv).encrypt(pad(flag, 16)).hex()
```

- **Cơ chế lỗi**: 30 ẩn / 20 phương trình trên GF(p) ⇒ `dim(ker A) = 10`, vô số nghiệm.
  Nhưng `c_i < 2^256` trong khi `p ≈ 2^1024` ⇒ nghiệm thật là **unique bounded solution**.
  Cái "bất khả thi" của Shamir (thiếu share) lại bị vô hiệu bởi **entropy thấp của hệ số**.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi (Intended)**: Ép người chơi từ bỏ phản xạ "Shamir → Lagrange" và
  nhận ra **small-coefficient lattice attack**. Hint "What are lattices?" chính là chỉ điểm thẳng.
  Bản **Revenge** hạ số điểm xuống 20 và đẩy p lên 1024-bit để trị Lagrange.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - *Bẫy #1*: Cố nội suy đa thức từ 20 điểm → thiếu 10 bậc tự do, không bao giờ khớp.
  - *Bẫy #2*: "Factor theorem / nested Horner":
    `Q_i(x) = Q_{i+1}(x)(x−X_{i+1}) + (Y_{i+1}−Y_i)/(X_{i+1}−X_i)` → tốn thời gian, vô dụng.
  - *Bẫy #3* (chết người): nhồi chuỗi SHA-256 vào z3/SMT như ràng buộc phi tuyến.
    Chuỗi SHA-256 **KHÔNG phải** để giải — nó chỉ để **xác minh** nghiệm sau LLL.
  - *Bẫy #4*: quên weight **p** ở hàng cuối → LLL trả về vector tầm thường.
  - *Bẫy #5*: `flag` bị redact trong `chall.py` nhưng **vẫn còn nguyên tiền tố**
    (`b"academy{REDACTED}"`) — nhìn kỹ là biết format nộp bài. Không nhìn → nộp sai wrapper.

- ⚡ **Intended vs Unintended**: Đúng ý đồ tác giả — Kannan embedding + LLL. Không có lỗi logic phụ.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP)

1. **Dựng hệ Vandermonde**: `A[i][j] = x_i^(29-j) (mod p)`, `y_i = pair_i`.
2. **Tìm một nghiệm riêng** `c0 = A.solve_right(y)` và **kernel** `{v : A·v ≡ 0 (mod p)}`.
3. **Dựng lattice** `L = ⟨ lifted(ker A), p·I_30 ⟩` → `dim 30`, `det = p^20`.
4. **Kannan embedding**: ghép hàng `(c0 | 1)` → lattice 31 chiều. Vector `(c_true | 1) ∈ L`
   với `‖·‖ ≈ 2^258`, trong khi Gaussian heuristic `≈ 2^682.7` ⇒ **gap ~2^424**.
5. **LLL** → chọn hàng có toạ độ cuối `±1` và `max|c_j| < 2^257` ⇒ 30 hệ số.
6. **Xác minh**: (a) khớp cả 20 điểm, (b) chuỗi `sha256(c_i) == c_{i+1}` (29 mắt xích),
   (c) sau khi giải mã: `sha256(flag) == c[0]`.
7. **Giải mã**: `AES-256-CBC(key = c[0], iv = 16*0x00)` → unpad → flag.

### 💻 PoC / Exploit Script Hoàn Chỉnh
```bash
$ cd ~/CTFLab/PicoCTF/2026/crypto/mss_advance_revenge
$ python3 solve.py          # orchestrate: parse → sage LLL → verify → AES decrypt
```
```text
[*] instance data: .../src/output.txt
[*] p = 1024-bit prime, 20 shares published, ct = 80 bytes (iv=0000...0000)
[*] lattice L: 30x30, det = p^20
[*] Gaussian heuristic ~ 2^682.7, target ||c|| ~ 2^258
[*] LLL ...
[+] short vector found and verified against all 20 shares
[*] SHA-256 chain c[i+1] = sha256(c[i]) valid for i=0..28: True
[*] c[0] = MASTER_KEY = 9081261051931120038172353843726882688610440861293371760870268309920687921885
[+] shares OK, SHA-256 chain OK (29 links)
[+] sha256(flag) == MASTER_KEY  (closes the loop)
[+] FLAG: academy{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}
```
*(Bước LLL nằm ở `solve.sage` (SageMath); file `chall.py` giữ nguyên bản BTC, parser trong
`solve.py` đọc trực tiếp định dạng `p = / pairs = / enc_flag = (...)`.)*

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
academy{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS)

- 🧠 **Kỹ thuật mới**: **Kannan embedding** cho hidden-small-solution trên hệ mod p;
  nhận diện "underdetermined + bounded coefficients = lattice problem".
- 🧠 **Số học ước lượng công lực**: target norm `2^258` vs Gaussian heuristic `2^682.7`,
  LLL factor `2^(n/4) ≈ 2^7.75` ⇒ thừa sức. *Luôn ước lượng trước khi code.*
- 🛠️ **Công cụ**: SageMath 10.9 (`matrix.LLL()`, `right_kernel()`, `hermite_form()`).
  Pipeline chạy ~6 giây cho lattice 31×31.
- ⚠️ **Sai lầm lãng phí thời gian**: coi chuỗi SHA-256 là ràng buộc phải "giải" thay vì
  "xác minh"; và thử factor-theorem. **Chuỗi hash = oracle kiểm tra, không phải phương trình.**
- 🔴 **BÀI HỌC ĐẮT NHẤT — đừng nộp flag của instance người khác.** Artifact của CyLab
  Academy được sinh **riêng cho từng người** (`p`, `pairs`, `enc_flag` khác nhau), và
  format cờ là `academy{...}` chứ không phải `picoCTF{...}`. Tôi từng lấy flag từ writeup
  public (`picoCTF{...}`) và bị portal trả "Incorrect flag" — dù flag đó tự-đúng với dữ
  liệu của writeup kia. **Tính nhất quán nội tại KHÔNG chứng minh flag đúng cho mình**:
  chỉ cần `chall.py` được phát công khai thì ai cũng chạy lại với FLAG tuỳ ý để tạo ra một
  bộ dữ liệu "tự khớp". Muốn chắc: **tự tải `output.txt` của chính mình rồi tự solve.**
- ⚠️ **Đọc kỹ nguồn trước khi vội**: `flag = b"academy{REDACTED}"` trong `chall.py` là
  bằng chứng quyết định về format — đọc nó trước cả khi giải, để không phí công đoán wrapper.
- ⚠️ **Bug môi trường**: sage bắc qua Docker (`-v $PWD:$PWD`) ⇒ **thư mục chứa script phải
  world-readable/executable** (Docker user ≠ host uid). Thư mục `700` → `Permission denied`
  khi sage prepare script. Fix: `chmod 755 <dir>` và để Sage best-effort in kết quả ra stdout.
- 📁 **Bug đường dẫn**: ban đầu đặt bài dưới `CTFtime/events/PicoCTF_2026/` là **sai** —
  `CTFtime/events/` chỉ chứa giải có trên ctftime.org; platform (picoCTF/OverTheWire/
  PortSwigger/TryHackMe) là thư mục **cùng cấp** với `CTFtime/`. Đã chuyển về
  `~/CTFLab/PicoCTF/2026/crypto/mss_advance_revenge/`.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để**: hệ số chia sẻ phải có **entropy ~ bằng mức modulus**.
  Sinh hệ số ngẫu nhiên đều trong `[0, p)` (hoặc `≥ p^(1/2)`), **tuyệt đối không** dùng
  `SHA-256` (256-bit) làm hệ số khi `p` là 1024-bit — chênh lệch ~2^768 là buffet cho LLL.
- 🛡️ **Đừng suy key từ hash của secret**: `MASTER_KEY = SHA256(flag)` biến `c[0]` thành
  mục tiêu duy nhất cần hạ; nếu `c[0]` random đủ lớn thì lattice cũng vô dụng.
- 🔒 **Defense-in-depth**:
  - Số điểm công bố phải **≥ degree** (đúng nguyên lý threshold), đừng "tối ưu" cho oai.
  - Nếu buộc dùng hệ số nhỏ → thêm **nhiễu (noise)** kiểu LWE để norm mục tiêu bị đẩy lên
    gần Gaussian heuristic (đây chính là lý do LWE ra đời).
  - Sau giải mã nên bind flag với **MAC/AEAD** (AES-GCM) thay vì CBC thô.

```
┌─[ STATUS ]───────────────────────────────────────────────┐
│ [✔] SOLVED   400 pts   flag.txt written   writeup archived│
│ EVENT: picoCTF 2026   CAT: crypto   OP: r00tK1ngX         │
└───────────────────────────────────────────────────────────┘
```
