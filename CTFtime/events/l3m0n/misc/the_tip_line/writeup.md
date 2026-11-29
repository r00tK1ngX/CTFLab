---
title: "THE TIP LINE — scrypt-sealed file + Vigenère trên transcript, flag nằm trong bản THẬT không phải register 2014"
ctf_event: "l3m0n"
category: "misc"
difficulty: "medium"
points: 444
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{444bf57d2a2a0b4737426d81447dd77c}"
tags: [misc, crypto, scrypt, vigenere, decoy-flag, narrative-auth]
---

# 🚩 [WRITEUP] THE TIP LINE — THE MENTALIST EP.2 (MISC)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

Đề đưa một file `.sealed` của "CBI Records" + tool `unseal.py`. Mở được file chỉ khi **cite đúng hai thứ** (scrypt n=131072, passphrase = `seal\nname`): seal = **flag của episode 1** (`L3m0n{34ed8ffb576461f4758511b909556c9c}`, evidence seal trên EX-14) và name = **`LANTERN MOTH`** (tên trên index card EX-14, tách khỏi phần chỉ dẫn `ASK FOR ...`).

Bên trong có `call_log.csv` + `transcripts.txt` với hai khối bản mã 5 chữ/nhóm. Khối `TL-1131` (12/11) là **Vigenère chu kỳ 9**, phải **bỏ một nhóm 5 chữ bị chép lặp** (do "line dropped") mới giải được; plaintext cho reference dạng NATO → flag. Khối `TL-1164A` (21/11) và dòng register chứa `L3m0n{m0th_t0_th3_fl4m3}` đều **do `jkeller` nhập năm 2014** ⇒ decoy.

- **Mục tiêu**: reference mà nguồn tin để lại, viết `L3m0n{reference}` (lowercase, chữ số giữ nguyên, không dấu cách).
- **Điểm gãy chính**: hai lớp — scrypt (phải có đúng cặp seal+name) và Vigenère bị lệch cột do một nhóm chép lặp.

---

## 02. TRINH SÁT & MỔ XẺ (RECON & ROOT CAUSE ANALYSIS)

### A. Triage
```bash
unzip -o tip_line_06-1147.zip     # tip_line_06-1147.sealed, unseal.py
head -c 200 tip_line_06-1147.sealed
# CBI-RECORDS-SEALED/1
# {"asks": ["Evidence seal of the exhibit the name was recovered from",
#           "Name the source registered under"], "kdf": "scrypt", "n": 131072,
#  "p": 1, "r": 8, "record": "Tip line, case 06-1147 (confidential source)",
#  "salt": "96f7fc078d2f75d149cc83ee3f88520c", "mac": "hmac-sha256",
#  "stream": "shake256", "unpack_to": "tip_line_06-1147"}
```

### B. Cơ chế seal (đọc từ docstring `unseal.py`)
```text
seal        strip whitespace, bỏ wrapper L3m0n{...}, lowercase
name        strip quote/space hai đầu, UPPERCASE, gộp whitespace
passphrase  seal + "\n" + name  (UTF-8)
64 byte     = scrypt(passphrase, salt, n=131072, r=8, p=1)   # 128 MiB, ~0.5 s/lần
bytes 0-31  -> SHAKE-256 -> XOR stream nội dung
bytes 32-63 -> HMAC-SHA256(header||body)  (verify TRƯỚC khi nhả nội dung)
```
Đây là thiết kế đúng: MAC kiểm trước khi XOR, nên sai cặp seal/name chỉ nhận một thông báo "the seal and name cited do not open this file", không rò rỉ gì. Nội dung sau khi giải là ZIP chứa `call_log.csv` + `transcripts.txt`.

- **Cơ chế lỗi của bài**: không có "lỗ hổng"; điểm khó là **khoá phải suy ra từ episode trước** (seal) **+ đọc đúng văn bản** (name tách khỏi câu chỉ dẫn).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**: dạy (1) passphrase = nối *hai* trường đã chuẩn hoá khác nhau (seal lowercase vs name UPPERCASE) — sai chuẩn hoá là sai khoá; (2) phá Vigenère **có lỗi truyền tin**, tức bản ghi không sạch: một nhóm bị chép lặp làm lệch cột khoá, tự plaintext sẽ "đúng ~600 chữ rồi thành rác" cảnh báo ngay.
- 🕳️ **Bẫy (decoy kép, cùng một kẻ: J. KELLER, 2014)**:
  1. `call_log.csv` dòng `TL-1164A` ghi "his reference ...: `L3m0n{m0th_t0_th3_fl4m3}`" — nhưng `entered_by=jkeller`, `entered_at=2014-08-02 23:07`. Đúng kẻ đã mở exhibit EX-14 trái phép trong EP1 (và là tác giả comment decoy trong JPEG).
  2. Cả cuộc gọi `TL-1164A` (21/11) là **mạo danh**: nó bảo "DISREGARD THE GROUPS I GAVE YOU ON THE TWELFTH" và đẩy sang `CURTIS DRAY`; trong khi chính TL-1131 (12/11) đã tự xác thực: *"I will not call this line again and if anyone calls after tonight using my name it is not me"*.
- 🧠 **Tư duy phải có**: tính xác thực của bản ghi quyết định flag, không phải "chuỗi nào trông giống flag". Hai chuỗi đều đúng format; chỉ metadata (ai nhập, khi nào) + nội dung tự mâu thuẫn mới phân xử được.
- ⚡ **Intended vs Unintended**: intended = 2 lớp (scrypt → Vigenère). Không có shortcut: muốn có seed của Vigenère vẫn phải mở được seal trước.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT

1. **Mở seal** (seal từ EP1, name tách khỏi câu chỉ dẫn):
   ```bash
   python3 unseal.py tip_line_06-1147.sealed \
     --seal 'L3m0n{34ed8ffb576461f4758511b909556c9c}' \
     --name 'LANTERN MOTH' --out released
   ```
   → `call_log.csv`, `transcripts.txt`. (Dán `ASK FOR "LANTERN MOTH"` vào `--name` ⇒ refused.)
2. **Ghép bản mã TL-1131 và sửa lỗi truyền tin**: 30 dòng × 50 chữ = 1 495 chữ; ghi chú `[23:26 The line dropped ... read the group before again]`, dòng 22 kết `FHMQY` và dòng 23 mở `FHMQY` ⇒ bỏ 5 chữ lặp → 1 490 chữ.
3. **Xác định chu kỳ khoá**: IC toàn chuỗi 0.0402 (đa bảng chữ); quét IC theo cột, đỉnh tại các bội của **9** ⇒ key length 9.
4. **Giải khoá từng cột** bằng chi-square với tần suất tiếng Anh ⇒ key `JUOFWYRXT`; plaintext 1 490 chữ tiếng Anh trôi chảy (assert tiền tố `FORTHEAGENTONTHEMARSHCASE`).
5. **Đọc reference**: đoạn `REFERENCEBEGINS ... REFERENCEENDS` là chuỗi NATO → hex.
6. **Giải mã TL-1164A** với key `LANTERNMOTH` (tên nguồn tin) để thấy nó là kẻ mạo danh; đối chiếu `call_log.csv` thấy `jkeller/2014` ⇒ loại.
7. **Nộp & read-back**: `status: correct`, value 450, `solved_by_me=true`, `attempts=1`, place 89th, score 2827.

### 💻 PoC hoàn chỉnh (`./solve.py`)
```text
[+] released: call_log.csv (8071 byte)
[+] released: transcripts.txt (4341 byte)
[+] TL-1131: bỏ nhóm lặp 'FHMQY' ở đầu dòng 23
[+] TL-1131: key='JUOFWYRXTJUOFWYRXT' (len 18), 1490 chữ, plaintext hợp lệ
[+] TL-1164A: key='LANTERNMOTH', plaintext hợp lệ
[*] Nguồn tin tự xác thực: 'if anyone calls after tonight using my name it is not me'
[!] DECOY trong register: L3m0n{m0th_t0_th3_fl4m3} (entered_by=jkeller, entered_at=2014-08-02 23:07)
[+] reference (NATO) : 444BF57D2A2A0B4737426D81447DD77C
[+] name to ask for  : CLARAHOLLOWAY
[FLAG] L3m0n{444bf57d2a2a0b4737426d81447dd77c}
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{444bf57d2a2a0b4737426d81447dd77c}
```

Chuỗi NATO gốc (TL-1131): `FOUR FOUR FOUR BRAVO FOXTROT FIVE SEVEN DELTA TWO ALPHA TWO ALPHA ZERO
BRAVO FOUR SEVEN THREE SEVEN FOUR TWO SIX DELTA EIGHT ONE FOUR FOUR SEVEN DELTA DELTA SEVEN SEVEN CHARLIE`
→ `444BF57D2A2A0B4737426D81447DD77C` → lowercase.

**Tên phải hỏi cho episode sau**: `CLARA HOLLOWAY` (CHARLIE LIMA ALPHA ROMEO ALPHA / HOTEL OSCAR LIMA LIMA OSCAR WHISKEY ALPHA YANKEE). Bản `CURTIS DRAY` là của kẻ mạo danh TL-1164A.

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA

- 🧠 **Vigenère bị lỗi truyền tin**: chu kỳ khoá 9 mà bản ghi bị lặp 5 chữ ⇒ mọi ký tự sau điểm lỗi lệch 5 mod 9. Dấu hiệu: IC theo cột vẫn cao nhưng plaintext đúng ~600 chữ rồi thành rác. Sửa dữ liệu đầu vào trước, đừng đổi khoá.
- 🧠 **IC theo cột có thể đỉnh ở bội số của chu kỳ** (9/18/27/36). Khoá in ra `JUOFWYRXTJUOFWYRXT` không sai — chỉ là 18 = 2×9.
- 🛠️ **Chuẩn hoá passphrase là một nửa của khoá**: seal lowercase + name UPPERCASE, nối bằng `\n`. Chỉ cần một ký tự lệch là scrypt ra 64 byte khác ⇒ luôn đọc hàm `normalize_*` của tool thay vì đoán.
- 🧠 **Flag-format không chứng minh tính thật**: cả `L3m0n{m0th_t0_th3_fl4m3}` (register) và reference NATO đều hợp lệ. Phân xử bằng **provenance** (`entered_by=jkeller`, `entered_at=2014`) và **tự mâu thuẫn nội tại** ("if anyone calls after tonight using my name it is not me").
- 🛠️ **Script tự crack**: `find_key_len` (IC trung bình theo cột) + `crack_vigenere` (chi-square từng cột) — đủ cho bản mã ~1 500 chữ, không cần tool ngoài.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá "lỗi" của Records**: dùng KDF có MAC — bài này làm ĐÚNG (scrypt + HMAC check-before-release). Vấn đề là **quy trình người**, không phải crypto: bản ghi cho phép `entered_by` khác người trực ca và **7 năm sau vẫn được sửa** mà không có phê duyệt thứ hai.
- 🔒 **Defense-in-Depth**:
  1. Register append-only + chữ ký số theo từng entry (ai, khi nào, hash của entry trước) — sửa 2014 sẽ lộ ngay.
  2. Tách quyền "ghi bản ghi" và "sửa bản ghi"; mọi sửa sau N ngày phải có second reviewer.
  3. Với nguồn tin: cơ chế tự xác thực (như câu "if anyone calls after tonight using my name it is not me") phải được đưa vào **checklist tiếp nhận** — desk phải hỏi, không chỉ ghi âm.
  4. Dữ liệu truyền qua điện thoại cần **checksum/khối dư** để phát hiện nhóm bị đọc lặp (bài học từ "line dropped").
