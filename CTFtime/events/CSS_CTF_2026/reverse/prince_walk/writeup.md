---
title: "prince_walk"
ctf_event: "CSS_CTF_2026"
category: "reverse"
difficulty: "Medium"
points: 50
date: "2026-10-01"
operator: "r00tK1ngX"
flag: "CSSCTF{P12INC3_0R_P1NC3?}"
tags: [reverse_engineering, game_hacking, memory_editing, pince, gdb]
---

# 🚩 [WRITEUP] prince walk (REVERSE ENGINEERING)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
- **Tóm tắt mục tiêu**: Phân tích tệp nhị phân trò chơi giả lập định vị không gian `prince_walk` (ELF 64-bit stripped) nhằm đưa toạ độ người chơi từ $(1, 1)$ tới vị trí cột mốc hồi phục tín hiệu $(999999, 999999)$ để kích hoạt giải mã cờ.
- **Mục tiêu**: Thu hồi cờ ẩn trong hàm giải mã trạng thái khi avatar đạt mốc $X = 999999, Y = 999999$.
- **Lỗ hổng cốt lõi & Phương pháp**:
  - Tác giả thiết kế bài như một bài tập thực hành công cụ biên tập bộ nhớ PINCE (Cheat Engine trên Linux).
  - Tọa độ người chơi được lưu trữ bằng các biến kiểu `int32_t`.
  - Hàm kiểm tra và giải mã flag tại offset `0x2c52` nhận hai tham số toạ độ `X` và `Y`. Khi $X = 999999$ (`0xf423f`) và $Y = 999999$ (`0xf423f`), hàm kích hoạt một thuật toán máy ảo tính toán 8320 vòng kết hợp hoán vị và băm FNV-1a để giải mã chuỗi cờ.
  - Sử dụng GDB (hoặc binary patching/PINCE) để gọi trực tiếp hàm `fcn.00002c52(999999, 999999, buf, 128)` giúp thu hoạch cờ ngay lập tức mà không cần đi bộ thủ công hàng triệu bước qua giao diện terminal.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu (File & Checksec)
```bash
file ./src/prince_walk
# ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, stripped

checksec --file=./src/prince_walk
# RELRO: Full RELRO | STACK CANARY: Canary found | NX: NX enabled | PIE: PIE enabled
```

### B. Mổ Xẻ Điểm Gãy Mã Nguồn & Logic Game
Khi trích xuất chuỗi ký tự bằng `strings`, ta phát hiện:
```text
A terminal sandbox for PINCE Int32 memory-editing practice.
PLAYER  X: %d  Y: %d
TARGET  X: 999999  Y: 999999
"You understand memory editing."
"Developer: No you didn't. MISSION COMPLETE"
```

Tìm kiếm hằng số `999999` (`0xf423f`) trong disassembly:
- Tại offset `0x2cb3`:
  ```asm
  cmp DWORD PTR [rbp-0x1b4], 0xf423f   # X == 999999?
  jne 2ccb
  cmp DWORD PTR [rbp-0x1b8], 0xf423f   # Y == 999999?
  je  2cd5                             # Nếu đúng -> Nhảy vào khối giải mã Flag!
  ```
- Khối mã từ `0x2cd5` đến `0x33eb`:
  - Khởi tạo 16 giá trị seed từ $X$ và $Y$ thông qua các phép `rol` (`0x2bf8`) và `murmur_fmix32` (`0x2c18`).
  - Chạy vòng lặp 8320 bước (`0x2080`) đọc mảng tham số 66KB trong `.rodata` tại `0x4a80`.
  - Sinh chuỗi cờ vào buffer `[rbp-0xa0]`, kiểm tra tính toàn vẹn bằng FNV-1a hash (`0x811c9dc5`, nhân `0x1000193`).
  - Gọi `memcpy(out_buf, &flag_buf[1], len)` để sao chép kết quả.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Tác giả muốn thử thách khả năng can thiệp bộ nhớ thời gian thực (Live Memory Editing) trên hệ điều hành Linux bằng PINCE (PTRACE-based frontend tương tự Cheat Engine).
  - Người chơi thông thường di chuyển bằng phím WASD chỉ có thể tăng/giảm toạ độ mỗi lần 1 đơn vị. Đi bộ từ $(1, 1)$ tới $(999999, 999999)$ sẽ tốn hàng tháng trời bấm phím.
  - Ý đồ chính là buộc người chơi tìm vùng nhớ chứa biến toạ độ `int32_t` và chỉnh sửa giá trị thành `999999`.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Trò chơi có cơ chế kiểm tra TTY/interactive terminal (`isatty`) và các bẫy địa hình ("A tree. Famously difficult to walk through."). Nếu cố gắng viết script tự động gửi phím qua stdin không mở PTY, chương trình sẽ từ chối khởi chạy.
  - Phân tích tĩnh hàm `0x2c52` bằng tay rất tốn công vì có tới 8320 bước biến đổi trạng thái phi tuyến. Tuy nhiên, nhận diện đây là hàm thuần tuý (pure function) cho phép ta triệu gọi trực tiếp bằng debugger mà không cần giải mã thuật toán bên trong.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Xác Định Địa Chỉ Tuyệt Đối & Hàm Mục Tiêu
- Nhị phân là PIE (Position Independent Executable). Khi chạy dưới GDB với `set disable-randomization on`, base address mặc định là `0x555555554000`.
- Hàm giải mã cờ: `0x555555554000 + 0x2c52 = 0x555555556c52`.
- Hàm nhận signature: `int f(int X, int Y, char* out_buf, size_t out_size)`.

### Bước 2: Tự Động Hóa Trích Xuất Bằng GDB Script
Tạo file kịch bản GDB tự động ngắt tại `main`, cấp phát bộ nhớ buffer và gọi hàm với tham số mục tiêu:
```gdb
set disable-randomization on
set pagination off
set confirm off
break *0x555555555b4e
run
set $buf = (char*)malloc(256)
call ((int(*)(int, int, char*, unsigned long))0x555555556c52)(999999, 999999, $buf, 128)
printf "FLAG_OUTPUT: %s\n", $buf
quit
```

### Bước 3: Thu Hoạch Flag
Chạy GDB ở chế độ batch:
```bash
gdb -batch -x /tmp/solve_prince.gdb ./src/prince_walk
```

Kết quả trả về trực tiếp trong console:
```text
Developer:
"No you didn't."

MISSION COMPLETE

CSSCTF{P12INC3_0R_P1NC3?}
```

---

## 05. BẰNG CHỨNG THU PHỤC FLAG (FLAG CAPTURE PROOF)

```text
[+] Successfully captured flag: CSSCTF{P12INC3_0R_P1NC3?}
```

Flag chính thức:
```text
CSSCTF{P12INC3_0R_P1NC3?}
```

- Trạng thái nộp máy chủ CTFd:
```json
{
  "success": true,
  "data": {
    "status": "correct",
    "message": "Correct"
  }
}
```

---

## 06. TÔI HỌC ĐƯỢC GÌ? (LESSONS LEARNED)
1. **Lợi thế của Dynamic Execution trong Reversing**: Khi một hàm giải mã cờ là hàm độc lập (không phụ thuộc I/O hay biến toàn cục phức tạp), việc sử dụng Debugger (GDB) hoặc Harness để gọi trực tiếp hàm với input mong muốn sẽ tiết kiệm 95% thời gian so với việc decompile và viết lại thuật toán.
2. **Kỹ thuật Game Hacking cơ bản**: Các game client thường tin tưởng toạ độ người chơi phía máy khách. Nếu không có server-side validation hoặc anti-cheat/integrity checking, các biến trạng thái quan trọng (`X`, `Y`, máu, tiền) hoàn toàn có thể bị thay đổi qua debugger hoặc bộ nhớ tiến trình (`/proc/[pid]/mem`).

---

## 07. BIỆN PHÁP KHẮC PHỤC & PHÒNG THỦ (REMEDIATION & DEFENSIVE ENGINEERING)
- **Kiểm tra tính hợp lệ của di chuyển (Server-side Movement Validation)**:
  - Máy chủ hoặc logic quản lý phải kiểm tra khoảng cách di chuyển giữa các frame: $\Delta d \le v_{\max} \times \Delta t$. Không bao giờ chấp nhận bước nhảy tức thời từ $(1, 1)$ lên $(999999, 999999)$.
- **Bảo vệ toàn vẹn bộ nhớ (Memory Encryption & Obfuscation)**:
  - Không lưu toạ độ dưới dạng số nguyên thô (raw int32). Sử dụng mã hoá xor với khoá ngẫu nhiên thay đổi theo từng vòng lặp: `enc_x = x ^ key`.
  - Tích hợp `ptrace(PTRACE_TRACEME, ...)` hoặc quét luồng phụ để phát hiện debugger đang đính kèm vào tiến trình.
