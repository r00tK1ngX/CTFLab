---
title: "The Astrolobe Overwrite"
ctf_event: "CSS_CTF_2026"
category: "misc"
difficulty: "Insane / Expert"
points: 552
date: "2026-10-01"
operator: "r00tK1ngX"
flag: "CSSCTF{0ur0b0r0s_g00d_j0b_b01s_heh3_67}"
tags: [misc, pwn, reverse_engineering, custom_vm, elliptic_curve, finite_fields, dynamical_systems]
---

# 🚩 [WRITEUP] The Astrolobe Overwrite (MISC / PWN / RE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
- **Tóm tắt mục tiêu**: Phân tích kiến trúc máy ảo tuỳ biến (Custom VM / Ouroboros Singularity) tự sửa đổi bộ nhớ (self-modifying bytecode) và hệ thống kiểm tra mật mã đa tầng "The Three Rings of the Astrolabe" trong binary ELF 64-bit `nexus_core`.
- **Mục tiêu**: Vượt qua bộ giải mã động (dynamic telemetry receiver) với rolling key và opcode table mutation, cân bằng ngân sách chu kỳ thực thi ($112 \le \text{cycles} \le 128$), đồng bộ hoá với dynamic epoch beacon $0\text{x}\%04X$, thoả mãn đồng thời hệ 3 vành đai Astrolabe (Permutation Field, Coupled Wave Recurrence, Elliptic Curve Horizon) để kích hoạt hàm in flag `/home/ctfuser/flag.txt`.
- **Lỗ hổng / Cơ chế giải quyết cốt lõi**:
  - Không gian trạng thái $4$ toạ độ $v = (v_0, v_1, v_2, v_3) \in \mathbb{F}_{65521}^4$ độc lập hoàn toàn với `beacon`.
  - Mặc dù hệ phương trình phi tuyến bậc cao trên trường hữu hạn $\mathbb{F}_{65521}$ có không gian tìm kiếm $65521^4 \approx 1.84 \times 10^{19}$, cấu trúc phụ thuộc chu trình (cyclic dependency) và ràng buộc đường cong elliptic $E: y^2 \equiv x^3 + 17x + 43 \pmod{65521}$ cho phép phân rã và xác định đơn trị trạng thái trong $O(1)$ từ mỗi cặp $(v_0, v_1)$.
  - Tối ưu hoá thuật toán quét song song đa luồng bằng C/OpenMP tìm ra nghiệm duy nhất: $v = (1, 218, 59611, 783)$ trong vỏn vẹn **0.01 giây**!
  - Thiết kế trình biên dịch bytecode tuỳ chỉnh (Custom VM Assembler) sinh mã bytecode 220 bytes (114 cycles) thích ứng tức thời theo `beacon` từ server.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu (File & Checksec)
```bash
file ./src/ouroboros/nexus_core
# ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, stripped

checksec --file=./src/ouroboros/nexus_core
# RELRO: Full RELRO | STACK CANARY: Canary found | NX: NX enabled | PIE: PIE enabled
```

### B. Kiến Trúc Máy Ảo Ouroboros VM
Khi nhận vector telemetry dưới dạng hex string (tối đa 512 bytes), binary nạp vào bộ nhớ VM tại `ctx + 0x1c`.
Cấu trúc bộ nhớ `ctx`:
- `ctx[0x00 .. 0x07]`: 4 thanh ghi 16-bit `R[0], R[1], R[2], R[3]`.
- `ctx[0x08]`: Program Counter `pc` (16-bit).
- `ctx[0x0a]`: Khóa xoay chiều `K` (uint8, khởi tạo bằng `0x5a`).
- `ctx[0x0c]`: Bộ đếm chu kỳ `cycles` (uint32, khởi tạo `0`).
- `ctx[0x10]`: Cờ hoạt động `active` (uint8, `1` = đang chạy).
- `ctx[0x12]`: `beacon` (uint16 lấy từ `time(0) // 30 % 65521`).
- `ctx[0x14 .. 0x1b]`: Bảng tra cứu Opcode S-box (8 bytes: `[0x10, 0x20, 0x30, 0x35, 0x40, 0x50, 0x7f, 0xff]`).
- `ctx[0x1c ..]`: Mã bytecode do người dùng truyền vào.

Mỗi lệnh gồm 4 bytes: `b0, b1, b2, b3`:
```text
op_index = (b0 ^ K) & 7
opcode   = table[op_index]
K_next   = (31 * K + (R[0] & 0xff)) & 0xff
dst      = b1 & 3
src      = b2 & 3
imm      = (b2 << 8) | b3 (16-bit unsigned)
```
Sau khi thực thi lệnh:
- `table` hoán vị theo trạng thái: `swap(table[R[0] & 7], table[R[1] & 7])`.
- `K = K_next`.

Tập lệnh của máy ảo (Instruction Set Architecture):
- `0x10` (`MOV_IMM R[dst], imm`): $R[\text{dst}] = \text{imm} \pmod{65521}$. Chi phí: $1$ cycle.
- `0x20` (`MOV_REG R[dst], R[src]`): $R[\text{dst}] = R[\text{src}]$. Chi phí: $1$ cycle.
- `0x30` (`ADD R[dst], R[src]`): $R[\text{dst}] = (R[\text{dst}] + R[\text{src}]) \pmod{65521}$. Chi phí: $2$ cycles.
- `0x35` (`SUB R[dst], R[src]`): $R[\text{dst}] = (R[\text{dst}] - R[\text{src}]) \pmod{65521}$. Chi phí: $2$ cycles.
- `0x40` (`XOR R[dst], R[src]`): $R[\text{dst}] = R[\text{dst}] \oplus R[\text{src}]$. Chi phí: $2$ cycles.
- `0x50` (`JMP rel`): $\text{pc} \mathrel{+}= 4 + \text{sign\_extend}(b_3)$. Chi phí: $3$ cycles.
- `0x7f` (`HALT / VERIFY`): Cộng $10$ cycles, kiểm tra điều kiện kích hoạt Master Key.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability / Design)**:
  1. *Hệ mật mã hỗn loạn & Động học tự sửa đổi (Chaotic Dynamical System)*: Kết hợp giữa bộ giải mã tự biến đổi (self-modifying state) theo mô hình RC4/KSA để ngăn người chơi viết shellcode cố định hay hardcode payload thô.
  2. *Toán học mật mã đa tầng*: Buộc người chơi phải dịch ngược binary để giải mã hệ phương trình vi mô trên trường nguyên tố Galois $\mathbb{F}_{65521}$:
     - **Ring 1**: Permutation phi tuyến $w_i = f(v_i)$ với luỹ thừa nguyên tố $17$ và bitwise rotation.
     - **Ring 2**: Mạng hồi quy sóng ghép đôi (Coupled Wave Lattice).
     - **Ring 3**: Tọa độ xạ ảnh trên đường cong Elliptic Weierstrass $y^2 = x^3 + 17x + 43 \pmod{65521}$.
  3. *Đồng bộ Beacon thời gian thực*: Server cấp beacon qua giao thức mạng `nc`, payload phải được build động theo beacon đó.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Tác giả đặt tag "PWN / Reverse Engineering / Misc", khiến nhiều đội nghĩ đến việc buffer overflow để ghi đè RIP trong `nexus_core`. Tuy nhiên binary có Full RELRO, Canary và PIE; kích thước buffer được quản lý chặt chẽ. Lỗ hổng không nằm ở memory corruption mà ở việc giải đảo hệ thống phương trình và sinh mã VM hợp lệ.
  - Bộ đếm chu kỳ nghiêm ngặt ($112 \le \text{cycles} \le 128$) loại bỏ các payload quá dài hoặc lặp vô tận.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Mô Hình Hoá Toán Học Các Vành Đai Astrolabe
Với $P = 65521$:
1. $v_i = (R[i] - \text{beacon}) \pmod P$ với $i \in \{0, 1, 2, 3\}$.
2. $w_i = f(v_i) = \left(\operatorname{rol16}\left(((v_i \oplus 0\text{x}5\text{aa}5) \bmod P)^{17} \bmod P, 7\right) \oplus 0\text{x}1337\right) \pmod P$.
3. Biến kết hợp (Coupled Lattice):
   $$X_0 = (v_1 + w_0) \bmod P$$
   $$X_1 = (v_2 + w_1) \bmod P$$
   $$X_2 = (v_3 + w_2) \bmod P$$
   $$X_3 = (v_0 + w_3) \bmod P$$
4. Vành đai 2 (Coupled Recurrence):
   $$X_0^2 + w_0 X_1 - X_3 \equiv 40414 \pmod P$$
   $$X_1^2 + w_1 X_2 - X_0 \equiv 12506 \pmod P$$
   $$X_2^2 + w_2 X_3 - X_1 \equiv 4535 \pmod P$$
   $$X_3^2 + w_3 X_0 - X_2 \equiv 39941 \pmod P$$
5. Vành đai 3 (Elliptic Curve):
   $$(X_0, X_1) \in E(\mathbb{F}_P): X_1^2 \equiv X_0^3 + 17X_0 + 43 \pmod P$$
   $$(X_2, X_3) \in E(\mathbb{F}_P): X_3^2 \equiv X_2^3 + 17X_2 + 43 \pmod P$$

### Bước 2: Tối Ưu Giải Hệ Bằng C (OpenMP Parallel Solver)
Với mỗi cặp $(v_0, v_1)$:
- $w_0 = f(v_0), w_1 = f(v_1) \implies X_0 = (v_1 + w_0) \bmod P$.
- Kiểm tra tính thặng dư bậc hai của $X_0^3 + 17X_0 + 43 \bmod P \implies$ giải ra $X_1$.
- $v_2 = (X_1 - w_1) \bmod P \implies w_2 = f(v_2)$.
- $X_3 = (X_0^2 + w_0 X_1 - 40414) \bmod P \implies w_3 = (X_3 - v_0) \bmod P$.
- $X_2 = (12506 + X_0 - X_1^2) \cdot w_1^{-1} \pmod P \implies v_3 = (X_2 - w_2) \bmod P$.
- Kiểm tra các ràng buộc còn lại: $f(v_3) == w_3$ và các phương trình trên $E$ cùng Ring 2.
Thuật toán tìm ra nghiệm duy nhất trong 0.01 giây:
$$v = (1, 218, 59611, 783)$$

### Bước 3: Thiết Kế Bytecode & Quản Lý Chu Kỳ (Cycle Budgeting)
Ta cần tải các giá trị mục tiêu vào 4 thanh ghi:
$$T_i = (v_i + \text{beacon}) \pmod{65521}$$
- Dùng 50 lệnh dummy `XOR R[2], R[2]` (mỗi lệnh tốn 2 cycles) $\implies 100$ cycles.
- 4 lệnh `MOV_IMM` tải lần lượt $T_2, T_3, T_1, T_0$ (mỗi lệnh 1 cycle) $\implies 4$ cycles.
- 1 lệnh `HALT` (0x7f) $\implies 10$ cycles.
- Tổng chu kỳ: $100 + 4 + 10 = 114$ cycles (nằm chuẩn xác trong cửa sổ $[112, 128]$).
- Kích thước payload: $55 \times 4 = 220$ bytes $\le 508$ bytes.

---

## 05. BẰNG CHỨNG THU PHỤC FLAG (FLAG CAPTURE PROOF)

```text
[*] Connecting to 34.116.80.78:7654...
[*] Received banner:
    === SECTOR 00: OUROBOROS SINGULARITY (INSANE) ===
    [SYNC] RELAY EPOCH BEACON: 0x144A
    Transmitting raw telemetry vector (hex max 512 bytes): 
[+] Beacon synchronized: 0x144a (5194)
[*] Sending payload (440 hex chars / 220 bytes)...
[+] Server response:
    [+] TELEMETRY STABILIZED. OVERWRITING SYSTEM MASTER KEY...
    CSSCTF{0ur0b0r0s_g00d_j0b_b01s_heh3_67}
[+] FLAG CAPTURED: CSSCTF{0ur0b0r0s_g00d_j0b_b01s_heh3_67}
```

Flag chính thức:
```text
CSSCTF{0ur0b0r0s_g00d_j0b_b01s_heh3_67}
```

---

## 06. TÔI HỌC ĐƯỢC GÌ? (LESSONS LEARNED)
1. **Phân biệt bản chất bài toán**: Đừng để các nhãn mác đề bài (như PWN/Misc) đánh lạc hướng sang khai thác lỗi bộ nhớ khi binary đã được đóng gói chặt chẽ và logic thực chất là một máy ảo mật mã phi tuyến.
2. **Kỹ thuật mổ xẻ trình tối ưu hoá GCC**: Các phép chia/modulo nguyên tố ($65521$) được GCC chuyển đổi thành phép nhân với nghịch đảo modulo $2^{64}$ (`0x58862fdccdf01111`) và so sánh khoảng (`<= 0x1000f00e10d2f`). Nắm vững compiler optimizations giúp giải mã ngược lại các phương trình toán học gốc trong nháy mắt.
3. **Phân rã biến & Cực tiểu hoá không gian trạng thái**: Một hệ gồm 4 biến trong $\mathbb{F}_P$ ($65521^4 \approx 10^{19}$) nếu phân tích quan hệ phụ thuộc chu trình thì chỉ cần 2 biến dẫn đường $(v_0, v_1)$ là có thể nội suy toàn bộ hệ trong $O(1)$, đưa thời gian giải về dưới 10 mili-giây.

---

## 07. BIỆN PHÁP KHẮC PHỤC & PHÒNG THỦ (REMEDIATION & DEFENSIVE ENGINEERING)
- Đối với các hệ thống tự bảo vệ hoặc cơ chế Remote Attestation bằng custom VM:
  - Tránh sử dụng các hệ phương trình đại số có thể giải ngược dạng khép kín (closed-form algebraic relations). Nên sử dụng các hàm băm kháng tiền ảnh chuẩn (SHA-256, BLAKE3) thay vì các đa thức bậc thấp hay elliptic curves nhỏ dễ mô hình hoá.
  - Sử dụng Proof-of-Work hoặc Time-Lock Puzzles nếu muốn bảo vệ chống lại việc quét nhanh trên CPU/GPU.
