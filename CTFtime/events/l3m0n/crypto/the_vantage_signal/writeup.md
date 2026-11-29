---
title: "The Vantage Signal"
ctf_event: "L3m0nCTF 2026"
category: "crypto"
difficulty: "Medium"
points: 372
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{544a32937e725883092952efe86ba8b9}"
tags: [crypto, classical, polybius, vigenere, atbash, xor, affine, caesar, acrostic]
---

# 🚩 [WRITEUP] The Vantage Signal (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Bài mã hoá cổ điển 6 + 1 tầng trên cùng alphabet 36 ký tự (`a`–`z`, `0`–`9`). Tác giả lấy một chuỗi flag **32 ký tự hex**, dịch toàn bộ sang phải **4 bước (`+4 mod 36`)** rồi cắt thành 6 mảnh mã hoá bằng 6 thuật toán khác nhau. Khóa dịch `4` không nằm trong ciphertext mà ẩn trong **acrostic 4 đoạn văn mở đầu (`VOID`)** của Voice 7.

- **Mục tiêu**: Giải 6 fragment + Voice 7 trong `challenge.txt` → khôi phục flag `L3m0n{...}`.
- **Kỹ thuật**: Polybius 6×6, Vigenère mod 36 (`key="orbit"`), Atbash mod 36, XOR `0x2A`, trích xuất chu kỳ bước 4, Affine mod 36 `(5, 8)`, Acrostic (`VOID` → count `4`) → Caesar `-4 mod 36`.
- **Kết quả**: `L3m0n{544a32937e725883092952efe86ba8b9}` (372 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage
- Tệp đề bài: `challenge.txt` (5300 B).
- Alphabet dùng chung: `ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789"` (`a..z` = `0..25`, `0..9` = `26..35`).
- Bẫy decoy: `INTEGRITY TAG (base64)` = `Q1RGe05PVF9USEVfUkVBTF9GTEFHX0tFRVBfTE9PS0lOR30=` → `CTF{N0T_THE_REAL_FLAG_KEEP_LOOKING}`.

### B. Mổ xẻ từng Voice & Khám phá bất biến tập ký tự
Khi giải mã 6 fragment riêng lẻ:
1. **Voice 1 (`66 88 65 99 77 65 15`)** — Polybius 6×6 (`a-z0-9`), bỏ 3 cặp nhiễu ngoài `1..6` (`88, 99, 77`): `988e` (4 ký tự).
2. **Voice 2 (`LNEFU`)** — Vigenère mod 36, từ khóa ẩn trong đoạn mô tả (*"as though it were **orbit** a key rather than using one"*): key = `"orbit"` → `76d7b` (5 ký tự).
3. **Voice 3 (`18DA77CF6`)** — Atbash mod 36 (`35 - i`): `ib69cc74d` (9 ký tự).
4. **Voice 4 (`1c4e13`)** — XOR từng byte với `NOISE FLOOR = 0x2A`: `6d9` (3 ký tự).
5. **Voice 5 (`HBR6OIGIF1CJFNOIB9MC0O2A`)** — R.A. = `4h`, đếm bước 4 từ vị trí 1-based thứ 4 (`s[3::4]`): `6ijica` (6 ký tự).
6. **Voice 6 (`72S7X`)** — Affine mod 36 với `a = 5, b = 8` (`a_inv = 29`): `fecfd` (5 ký tự).

Ghép 6 mảnh (`ASSEMBLY NOTE`: *"concatenate the six results directly ... before doing anything else with them"*):
```text
988e76d7bib69cc74d6d96ijicafecfd   (32 ký tự)
```
**Quan sát then chốt**: Chuỗi 32 ký tự này **không hề chứa `0, 1, 2, 3`** và các ký tự ngoài hex chỉ gồm **`i` và `j`**. Toàn bộ 32 ký tự nằm gọn trong tập 16 phần tử `{4, 5, 6, 7, 8, 9, a, b, c, d, e, f, g, h, i, j}` — chính xác là ảnh của hệ hex `0-9a-f` qua phép dịch **`+4 mod 36`**!

7. **Voice 7 (The Final Voice)**:
   - *"read it again, from the top, and count only what stands at the front of the room."*
   - Chữ cái đầu 4 đoạn văn mở đầu: **V**antage / **O**fficers / **I**nstruments / **D**eep → `VOID`, độ dài **4** (4 đoạn văn).
   - Dịch ngược toàn bộ chuỗi 32 ký tự đi **`-4 mod 36`** → `544a32937e725883092952efe86ba8b9` (32 ký tự hex chuẩn).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Ngăn việc giải rời rạc từng mảnh rồi ghép thành flag luôn (do `v1`, `v4`, `v6` sau khi dịch `+4` vẫn trông giống hex nên dễ đánh lừa người giải).
  - Ép người chơi đọc kỹ `ASSEMBLY NOTE` (*"before doing anything else with them"*) và giải đố chữ ở phần mở đầu để lấy hệ số dịch `4` (`count` của `VOID`).
- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - `INTEGRITY TAG`: Flag giả `CTF{N0T_THE_REAL_FLAG_KEEP_LOOKING}`.
  - `REPETITIONS DETECTED: 7`: Nhiều người nhầm `7` là key Vigenère cho Voice 2 (`oqhix` / `eg78n`) thay vì manh mối chữ `orbit` trong đoạn mô tả.
  - Bẫy "đã giống hex": `988e`, `6d9`, `fecfd`, `76d7b` đều nằm sẵn trong `0-9a-f` khiến người giải chỉ tìm cách vá `i, j` ở Voice 3/5 mà quên áp dụng `-4` lên toàn bộ 32 ký tự.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

```bash
cd /home/r00tK1ngX/CTFLab/CTFtime/events/l3m0n/crypto/the_vantage_signal
python3 solve.py
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{544a32937e725883092952efe86ba8b9}
```

Bằng chứng server-side:
```json
{"success": true, "data": {"status": "correct", "message": "Correct", "l3mon": {"value": 372, "solves": 81}}}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Phân tích tập ký tự (Character-Set Invariant)**: Khi 27/32 ký tự đều lọt vào đúng tập con `{4..9, a..j}` (khuyết hoàn toàn `0..3` và `k..z`), xác suất ngẫu nhiên là `(16/36)^27 ≈ 2.5e-10` — dấu hiệu chắc chắn có phép dịch affine/caesar đồng nhất trên toàn chuỗi.
- ⚠️ **Sai lầm cần tránh**: Không bỏ qua phần hướng dẫn thứ tự xử lý (`before doing anything else with them`) và không chỉ sửa cục bộ các mảnh có ký tự lạ.
