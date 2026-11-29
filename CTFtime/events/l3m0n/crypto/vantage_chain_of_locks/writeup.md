---
title: "The Vantage Signal — Chain of Locks"
ctf_event: "L3m0nCTF 2026"
category: "crypto"
difficulty: "Easy"
points: 296
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{618a263bfbc00db79a556b497c1e532e}"
tags: [crypto, classical, polybius, vigenere, caesar, columnar-transposition, affine, chain]
---

# 🚩 [WRITEUP] The Vantage Signal — Chain of Locks (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Bài là một **chain 7 lớp mã hoá cổ điển** trên cùng một alphabet 36 ký tự (`a`–`z`, `0`–`9`).
> Không có key ẩn: plaintext của lớp trước chính là key của lớp sau. Chỉ cần decode đúng thứ tự
> 7 lớp là flag rơi ra. Không có "lỗ hổng" — đây là bài kiểm tra độ chính xác của việc áp dụng
> convention (chiều shift, thứ tự cột, tie-break khi sort keyword…).

- **Mục tiêu**: mở 7 lock lồng nhau trong `challenge.txt` → flag `L3m0n{...}`.
- **Kỹ thuật**: Polybius 6×6 → Vigenère → Caesar-36 → XOR → columnar transposition → affine mod 36
  → Vigenère.
- **Kết quả**: `L3m0n{618a263bfbc00db79a556b497c1e532e}` (296 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage

```
src/challenge.txt  3818 B
```
Nội dung: brief dạng "transmission log" + bảng grid tham chiếu + 7 khối `LOCK n` kèm mô tả
cách giải từng khối.

### B. Hằng số chung của toàn chain

```
ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789"     # 36 ký tự, a..9
GRID (6x6, hàng/cột 1..6):
  row1 abcdef   row2 ghijkl   row3 mnopqr
  row4 stuvwx   row5 yz0123   row6 456789
```
Quy ước: so sánh/giải mã **case-insensitive**; `0` là chữ số ở vị trí 26 (không phải chữ `o`).

### C. Mổ xẻ từng lock

| Lock | Đề bài | Dữ liệu | Cách giải | Plaintext (key kế) |
|---|---|---|---|---|
| 1 | 6×6 grid, no key | `13 33 31 15 42` | tra (row,col) | `comet` |
| 2 | repeating-key cipher | `R8XWTT` | Vigenère trừ key `comet` | `pulsar` |
| 3 | uniform shift, amount = len(prev key) | `TKH0RG` | Caesar-36 shift 6 | `nebula` |
| 4 | hex XOR với prev key ASCII | `1f1003060d13` | XOR `"nebula"` lặp | `quasar` |
| 5 | columnar transposition, kw = prev key | `TOMREE` | sort cột theo `quasar` | `meteor` |
| 6 | affine mod 36 | `QC120R8LCVK` | `a = shift−1 = 5`, `b = Σ prev key = 34` | `singularity` |
| 7 | repeating-key cipher | `O9LGMH3SNU0I8QHRKAMDPZMHKILP5KAX` | Vigenère trừ key `singularity` | `618a263bfbc00db79a556b497c1e532e` |

Chi tiết phép tính đáng chú ý:

```
L3: T(19)-6=13 n | K(10)-6=4 e | H(7)-6=1 b | 0(26)-6=20 u | R(17)-6=11 l | G(6)-6=0 a
L5: keyword "quasar" -> sort [(2,'a'),(4,'a'),(0,'q'),(5,'r'),(3,'s'),(1,'u')] -> order [2,4,0,5,3,1]
    ct T O M R E E đặt vào cột 2,4,0,5,3,1 -> pt[0..5] = M E T E O R
L6: a=5, a_inv=29 (5·29=145≡1 mod 36), b=(12+4+19+4+14+17)%36=70%36=34
    p = 29·(c-34) mod 36  -> singularity
```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Thiết kế **chain of trust**: mỗi plaintext là key cho lớp sau, nên người chơi không thể
    "nhảy cóc" — sai một lớp là toàn bộ phần sau vô nghĩa. Đây là cách tác giả buộc phải hiểu
    đúng **từng** convention thay vì đoán mò.
  - Chọn 7 thuật toán cổ điển khác nhau, tất cả trên **một alphabet 36 ký tự** để tránh việc
    phải nhớ nhiều bảng chữ; mọi "manh mối số học" (shift, a, b, thứ tự cột) đều suy ra từ
    plaintext liền trước ⇒ self-contained, không cần key ngoài.
  - Chủ đề thiên văn (Vantage Array, star charts) được dùng làm **checksum tinh thần**: 6 key
    đều là từ thiên văn (`comet, pulsar, nebula, quasar, meteor, singularity`) — nếu key ra
    không phải từ thiên văn thì chắc chắn sai convention.
  - Flag body là 32 hex — cho thấy tác giả chấm bằng so khớp chuỗi, không brute-force được.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. **"Hidden keys in the margins"**: brief nhấn mạnh *không có key ẩn*, nhưng người chơi quen
     bài Vantage Signal bản trước (id 41, có acrostic/voice ẩn) rất dễ đi tìm acrostic trong
     challenge.txt — lần này không có.
  2. **Lock 5 — columnar**: ciphertext viết HOA (`TOMREE`) gợi ý sai; nếu đọc cột theo thứ tự
     keyword *gốc* thay vì *sorted* sẽ ra "metoer"/"mteore" — vô nghĩa. Tie-break khi 2 cột
     cùng ký tự (`a` ở vị trí 2 và 4) phải theo **index**; đổi tie-break ra plaintext khác.
  3. **Lock 3 — "shift nằm trong độ dài"**: dễ nhầm sang shift = 6 vị trí khác (dùng giá trị
     alphabet của từ) hoặc shift ngược (+6) → ra chuỗi không phải từ.
  4. **Lock 6 — a = shift − 1**: nếu lấy nhầm `a = 6` thì `gcd(6,36)=6` ⇒ **không tồn tại nghịch
     đảo** ⇒ decrypt vô nghiệm; đây là "trap" toán học: 5 là số duy nhất gần 6 mà nguyên tố cùng
     nhau với 36.
  5. **Nhầm bài**: cùng tên "The Vantage Signal" nhưng id 41 là bài khác (413 TRP).
  6. **`0` vs `O`**: `TKH0RG`, `QC120R8LCVK` chứa zero; chép tay thành `O` là hỏng chain ngay.

- ⚡ **Intended vs Unintended**:
  - **Intended**: giải tuần tự 7 lớp, dùng plaintext trước làm key sau. Đúng như solve.
  - **Unintended**: không có đường tắt thực sự; vì final là 32 hex (không đoán được), muốn có
    flag buộc phải giải **đủ 7 lớp**. "Unintended" duy nhất là đoán từ thiên văn ở một lớp
    (vd nhận ra `meteor`/`singularity`) để tự sửa convention — nhưng vẫn là đọc đúng chain.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Dựng alphabet + grid** từ brief (36 ký tự; grid 6×6 đúng như bảng tham chiếu).
2. **L1**: tách cặp số, tra grid → `comet`.
3. **L2**: Vigenère trừ key `comet` (mod 36) → `pulsar`.
4. **L3**: shift = `len("pulsar") = 6`, trừ 6 mod 36 → `nebula`.
5. **L4**: XOR `1f1003060d13` với ASCII `"nebula"` lặp → `quasar`.
6. **L5**: sort cột của keyword `quasar` (tie-break index) → order `[2,4,0,5,3,1]`; đặt
   `TOMREE` vào các cột theo order → `METEOR`.
7. **L6**: `a = 6−1 = 5`, `b = Σ pos("meteor") % 36 = 34`, `a_inv = 29` → `singularity`.
8. **L7**: Vigenère trừ key `singularity` → `618a263bfbc00db79a556b497c1e532e`.
9. **Kiểm tra**: body đúng 32 ký tự hex, 6 key trung gian đều là từ thiên văn (self-check).
10. **Nộp**: `POST /api/v1/challenges/attempt` (kèm `CSRF-Token`) → `correct`, 296 TRP.

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/crypto/vantage_chain_of_locks
python3 solve.py
# [1] comet  [2] pulsar  [3] nebula  [4] quasar  [5] METEOR  [6] singularity  [7] 618a...532e
# [+] FLAG: L3m0n{618a263bfbc00db79a556b497c1e532e}
```
Code: `./solve.py` — mỗi hàm một lớp (`polybius`, `vig_dec`, `caesar_dec`, `xor_hex`,
`columnar_dec`, `affine_dec`) + assert body là 32 hex.

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{618a263bfbc00db79a556b497c1e532e}
```

Bằng chứng server-side:
```
attempt -> {"success":true,"data":{"status":"correct","message":"Correct",
            "l3mon":{"value":296,"solves":102,...}}}   HTTP 200
```

---

## 06. KIẾN THỨC & BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - "Chain of locks": plaintext trước = key sau ⇒ sai một lớp là mất toàn bộ; nhưng cũng cho
    **self-check** rất mạnh (kết quả trung gian phải là từ có nghĩa).
  - Columnar transposition: phân biệt rõ hai chiều (đọc cột theo key gốc vs key sorted) và
    **tie-break theo index** khi keyword có ký tự lặp.
  - Affine mod 36: điều kiện tồn tại nghịch đảo là `gcd(a,36)=1`; `a=6` sẽ vô nghiệm ⇒ chính
    điều này xác nhận `a=5` là đáp án đúng.
  - Polybius 6×6 mở rộng để chứa cả chữ số: row/col 1-indexed.
- 🛠️ **Công cụ**: Python thuần, mỗi lớp một hàm nhỏ; đối chiếu `assert` để tránh "đúng mà lệch".
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Đi tìm key ẩn/acrostic (di sản từ bài Vantage Signal id 41) — brief nói rõ là **không có**.
  - Chép `0` thành `O` hoặc coi ciphertext HOA là khác alphabet.
  - Quên tie-break khi sort keyword `quasar` (2 chữ `a`).
  - Nhầm id 41 và id 66 khi mở board.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để** (nếu đây là hệ thống thật):
  - Không xếp nhiều cipher cổ điển "lồng nhau" để bảo mật: mỗi lớp cổ điển đều thừa hưởng
    weakness của lớp trước (statistical, known-plaintext). Dùng AEAD hiện đại + key management.
  - Không derive key từ plaintext của lớp trước: nếu plaintext lộ một phần, toàn chain lộ.
    Dùng KDF có salt/context (HKDF) để tách key theo mục đích.
- 🔒 **Defense-in-depth**:
  - Nếu cần "chain" cho mục đích sư phạm: vẫn nên dùng KDF + AEAD (AES-GCM/ChaCha20-Poly1305),
    mỗi lớp có nonce riêng và tag xác thực để phát hiện sai thứ tự/sai key ngay lập tức, thay
    vì để người giải tự phát hiện qua "plaintext vô nghĩa".
  - Kiểm thử tự động cho convention (chiều shift, tie-break sort) — đây chính là nơi dễ sai
    nhất khi triển khai transposition/affine.
