---
title: "[DEMO] Compiled"
ctf_event: "CSS_CTF_2026"
category: "reverse"
difficulty: "Easy"
points: 0
date: "2026-09-29"
operator: "r00tK1ngX"
flag: "DoYouEven_init"
tags: [reverse, elf, scanf-parsing, strcmp, thm-port]
---

# 🚩 [WRITEUP] [DEMO] Compiled (REVERSE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Thử thách yêu cầu phân tích ngược một file thực thi ELF 64-bit x86-64 xuất xứ từ phòng "Compiled" trên TryHackMe. Chương trình sử dụng hàm `scanf` với định dạng chuỗi `DoYouEven%sCTF` để trích xuất phần nội dung người dùng nhập vào biến đệm cục bộ, sau đó dùng `strcmp` đối chiếu với chuỗi đích `_init`. Bằng cách nhập chuỗi `DoYouEven_init`, `scanf` sẽ nhận diện tiền tố và nạp `_init` vào bộ đệm, thỏa mãn nhánh điều kiện thành công và in ra `Correct!`.
- **Mục tiêu**: Tìm mật khẩu / chuỗi đầu vào hợp lệ để chương trình in ra `Correct!`.
- **Lỗ hổng chính**: Insecure Input Validation & Hardcoded String Comparison in Binary Logic (CWE-20 / CWE-591).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (File & Strings)
```bash
file ./src/Compiled
strings ./src/Compiled | grep -E "Password|CTF|_init"
```
- **Kết quả strings:**
  ```text
  Password: 
  DoYouEven%sCTF
  __dso_handle
  _init
  Correct!
  Try again!
  ```

### B. Mổ Xẻ Luồng Mã Máy (Assembly Disassembly & Tracing)
- Quan sát hàm `main` được dịch ngược từ hợp ngữ x86-64:
```assembly
# 1. Khởi tạo mảng ký tự "StringsIsForNoobs" trên stack nhằm đánh lừa người chơi
movabs rax, 0x4973676e69727453   # "StringsI"
movabs rdx, 0x626f6f4e726f4673   # "sForNoob"
mov    QWORD PTR [rbp-0x40], rax
mov    QWORD PTR [rbp-0x38], rdx
mov    WORD PTR [rbp-0x30], 0x73 # "s\0"

# 2. In lời nhắc "Password: " và đọc dữ liệu qua scanf
lea    rax, [rbp-0x20]           # Vùng đệm nhận chuỗi
mov    rsi, rax
lea    rdi, [rip+0xe4b]          # "DoYouEven%sCTF"
call   __isoc99_scanf

# 3. So sánh chuỗi đã đọc với "_init"
lea    rax, [rbp-0x20]
lea    rdx, [rip+0xe1b]          # "_init"
call   strcmp
test   eax, eax
jne    1235                      # Nếu != 0 -> Nhảy sang "Try again!"
lea    rdi, [rip+0xe0b]          # "Correct!"
call   printf
```
- **Cơ chế lỗi:**
  - Định dạng `scanf("DoYouEven%sCTF", buffer)` yêu cầu đầu vào khớp với tiền tố `DoYouEven`, phần `%s` tiếp tục đọc các ký tự không phải khoảng trắng vào `buffer` cho đến khi gặp khoảng trắng hoặc kết thúc luồng.
  - Khi người dùng nhập `DoYouEven_init`, `DoYouEven` được tiêu thụ làm tiền tố, chuỗi `_init` được lưu trọn vẹn vào `buffer`.
  - Phép so sánh `strcmp(buffer, "_init")` trả về `0`, kích hoạt nhánh in `Correct!`.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu người ra đề nghĩ gì khi thiết kế bài toán này.*

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Tác giả đặt tiêu đề mô tả *"Strings can only take you so far"* để cảnh báo rằng chạy `strings` đơn thuần sẽ thấy nhiều chuỗi rời rạc (`DoYouEven%sCTF`, `__dso_handle`, `_init`) nhưng không thể biết thứ tự ghép nối nếu không mở disassembler (Ghidra, IDA, objdump, GDB).
  - Tác giả cố tình nạp chuỗi `StringsIsForNoobs` lên stack ở đầu hàm `main` nhưng không dùng đến để làm bẫy tâm lý (Rabbit hole) cho những ai chỉ đọc chuỗi thô.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Chuỗi `StringsIsForNoobs` trên stack: Dễ khiến người chơi tưởng đây là mật khẩu cần tìm.
  - Phần hậu tố `CTF` trong `DoYouEven%sCTF`: Dễ khiến người chơi nhập `DoYouEven_initCTF`, nhưng thực tế `scanf` với `%s` sẽ nuốt luôn cả chuỗi `_initCTF` vào buffer nếu không có dấu ngắt, dẫn đến `strcmp` thất bại.

- ⚡ **Intended Solve vs Unintended Solve**:
  - Khai thác hoàn toàn đúng theo Intended Path thông qua việc phân tích luồng điều khiển (Control Flow) và cơ chế đọc tham số của `scanf`.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Đọc hợp ngữ hàm `main` để xác định biến nhận giá trị và chuỗi so sánh mục tiêu (`_init`).
2. **Bước 2**: Nhận biết cơ chế phân tích cú pháp của format string `DoYouEven%sCTF`.
3. **Bước 3**: Ghép chuỗi đầu vào chính xác: `DoYouEven` + `_init` = `DoYouEven_init`.
4. **Bước 4**: Chạy thử nghiệm trên binary để xác nhận output `Correct!`.

### 💻 PoC / Solver Script Hoàn Chỉnh (`solve.py`)
```python
#!/usr/bin/env python3
import subprocess
from pathlib import Path

BINARY = Path(__file__).parent / "src" / "Compiled"
PASSWORD = "DoYouEven_init"

proc = subprocess.run([str(BINARY)], input=PASSWORD + "\n", capture_output=True, text=True)
if "Correct!" in proc.stdout:
    print(f"[+] Password validated: {PASSWORD}")
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
DoYouEven_init
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật học được**:
  - Cơ chế nhận dạng và phân tích cú pháp của hàm `scanf` với các chuỗi định dạng hỗn hợp (mixed format strings).
  - Cách phân biệt giữa chuỗi rác/bẫy tâm lý được nạp lên stack và chuỗi thực sự tham gia vào luồng logic so sánh.
- 🛠️ **Công cụ sử dụng**: `objdump`, `GDB/pwndbg`, `readelf`, `python3`.
- ⚠️ **Kinh nghiệm**: Không bao giờ đoán mò chuỗi kết hợp khi chưa debug hoặc đọc kỹ các lệnh nhảy (`jne`, `je`, `js`).

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Cách vá lỗi triệt để**:
  1. **Không hardcode chuỗi xác thực**: Mật khẩu kiểm tra phải được lưu dưới dạng Salted Cryptographic Hash (ví dụ Argon2id, bcrypt, PBKDF2) thay vì so sánh chuỗi bản rõ (`strcmp`).
  2. **Tránh dùng scanf không giới hạn độ dài**: `scanf("%s", ...)` có nguy cơ gây tràn bộ đệm (Buffer Overflow). Nên sử dụng `fgets` với kích thước bộ đệm cố định.
