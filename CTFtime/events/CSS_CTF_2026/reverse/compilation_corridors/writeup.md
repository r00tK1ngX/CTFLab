---
title: "[DEMO] Compilation corridors"
ctf_event: "CSS_CTF_2026"
category: "reverse"
difficulty: "Warmup / Easy"
points: 0
date: "2026-09-29"
operator: "r00tK1ngX"
flag: "css{EverythingsOpensourceIfYouKnowAssembly}"
tags: [reverse, elf, strings, rodata, static-analysis]
---

# 🚩 [WRITEUP] [DEMO] Compilation corridors (REVERSE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Thử thách cung cấp một tệp thực thi ELF 64-bit x86-64 chưa bị strip (`not stripped`). Tác giả ngụ ý "bí mật được giấu an toàn trong binary", tuy nhiên toàn bộ chuỗi ký tự Flag được nhúng trực tiếp dưới dạng hằng số chuỗi (string literal) trong phân vùng dữ liệu chỉ đọc `.rodata`. Kẻ tấn công có thể trích xuất cờ ngay lập tức bằng tiện ích `strings` hoặc đọc bảng hex của `.rodata` mà không cần chạy hay gỡ lỗi chương trình.
- **Mục tiêu**: Trích xuất chuỗi bí mật được giấu bên trong file thực thi đã biên dịch.
- **Lỗ hổng chính**: Plaintext Sensitive Information in Compiled Binary / Hardcoded Secret in `.rodata` (CWE-312 / CWE-540).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (File Identification & Metadata)
```bash
file ./src/challenge
```
- **Kết quả:**
  ```text
  ./src/challenge: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, interpreter /lib64/ld-linux-x86-64.so.2, BuildID[sha1]=53ff32420c5833366cfbeb7ae1fd72404003e715, for GNU/Linux 6.1.0, not stripped
  ```

### B. Mổ Xẻ Điểm Gãy Mã Nguồn & Cấu Trúc Binary
- Khi mã nguồn C được biên dịch bằng `gcc`/`clang`, các chuỗi hằng số dùng trong hàm `printf`/`puts` sẽ được gom lại và đặt cố định trong phân vùng `.rodata` (Read-Only Data) của file ELF.
- Dùng `readelf -x .rodata ./src/challenge` để kiểm tra trực tiếp vùng nhớ:
```text
Hex dump of section '.rodata':
  0x00002060 456e7465 72207061 7373776f 72643a20 Enter password: 
  ...
  0x000020a0 53756363 6573730a 466c6167 3a206373 Success.Flag: cs
  0x000020b0 737b4576 65727974 68696e67 734f7065 s{EverythingsOpe
  0x000020c0 6e736f75 72636549 66596f75 4b6e6f77 nsourceIfYouKnow
  0x000020d0 41737365 6d626c79 7d000000 00000000 Assembly}.......
  0x00002100 57726f6e 67207061 7373776f 7264203a Wrong password :
```
- **Cơ chế lỗi:** Trừ khi lập trình viên chủ động mã hóa/làm rối (Obfuscation / XOR-encryption), quá trình biên dịch từ C sang mã máy không tự động mã hóa chuỗi ký tự. File nhị phân lưu trữ các chuỗi ở dạng ASCII/UTF-8 nguyên thủy.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu người ra đề nghĩ gì khi thiết kế bài toán này.*

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Đây là bài Warmup nhập môn phân tích ngược (Intro Reverse Engineering) của giải CSS CTF 2026.
  - Tác giả đặt tên flag đầy ẩn ý: `css{EverythingsOpensourceIfYouKnowAssembly}` ("Mọi thứ đều là mã nguồn mở nếu bạn biết hợp ngữ").
  - Mục tiêu sư phạm: Dạy cho người chơi kỹ năng đầu tiên khi tiếp cận một binary lạ là **Static Triage**: Kiểm tra strings, metadata, và section headers trước khi mở Ghidra / IDA Pro hay gỡ lỗi bằng GDB.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Binary được biên dịch kèm các hàm bảo vệ AddressSanitizer (`__asan_stack_malloc`), có thể khiến người chơi lầm tưởng đây là bài pwn phức tạp về tràn bộ đệm nếu nhìn lướt qua assembly mà không kiểm tra strings trước.

- ⚡ **Intended Solve vs Unintended Solve**:
  - Hoàn toàn đúng theo Intended Path của bài Warmup: Dùng `strings` bắt flag trong 1 giây.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Lệnh 1 dòng trên Terminal:
```bash
strings ./src/challenge | grep -i "css{"
```

### 💻 PoC / Solver Script Hoàn Chỉnh (`solve.py`)
```python
#!/usr/bin/env python3
import subprocess, re
from pathlib import Path

target = Path(__file__).parent / "src" / "challenge"
output = subprocess.run(["strings", str(target)], capture_output=True, text=True).stdout
flag = re.search(r"css\{[^}]+\}", output).group(0)
print(f"[+] Flag captured: {flag}")
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
css{EverythingsOpensourceIfYouKnowAssembly}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật học được**:
  - Biên dịch (Compilation) chỉ là quá trình chuyển đổi cú pháp ngôn ngữ bậc cao sang chỉ lệnh CPU, không phải là cơ chế bảo mật (Security through Compilation is an illusion).
  - Phân vùng `.rodata` là nơi đầu tiên cần soi khi trinh sát một file ELF.
- 🛠️ **Bộ công cụ cốt lõi**: `file`, `strings`, `readelf`, `objdump`.
- ⚠️ **Kinh nghiệm thực chiến**: "Strings first, disassembler second" — Luôn chạy `strings` trước khi tốn hàng giờ đọc mã assembly!

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Cách vá lỗi triệt để**:
  1. **Không lưu trữ secrets trong client binary**: Token, key mật mã, hoặc logic nhạy cảm cần được quản lý tại backend server qua API xác thực.
  2. **String Obfuscation**: Nếu bắt buộc phải nhúng chuỗi vào binary (ví dụ khóa API phía client), phải làm rối bằng cách chia nhỏ mảng byte, mã hóa XOR thời điểm compile-time (ví dụ dùng C++ constexpr template meta-programming) và chỉ giải mã trên bộ nhớ RAM ngay trước khi dùng.
  3. **Strip symbols**: Luôn chạy `strip --strip-all binary` trước khi release để loại bỏ thông tin gỡ lỗi và bảng biểu tượng (Symbol table).
