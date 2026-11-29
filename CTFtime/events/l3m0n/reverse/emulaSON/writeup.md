---
title: "emulaSON"
ctf_event: "l3m0nCTF"
category: "reverse"
difficulty: "Medium"
points: 0
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{0d2bbd654d34219219e49382f2171cea}"
tags: [reverse, vm, polyglot, anti-debug, z3, emulator]
---

# 🚩 [WRITEUP] emulaSON (REVERSE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Bài cho một file `yolo.png` — thực chất là **polyglot JPEG + ELF64**: ảnh meme
> "Are ya winning, son?" ở đầu file, và một **binary VM 8-bit tự chế** bị nhét vào
> từ offset `104470`. Binary không có flag nhúng: nó băm 32 byte thân flag qua 496
> instruction bytecode (opcode bị mã hoá, key giải mã tự biến đổi) rồi trộn thêm 4
> vòng `rol`+`XOR` và `memcmp` với hằng số trong `.rodata`. Muốn thắng phải viết lại
> **trình mô phỏng VM**, nghịch đảo phần trộn, rồi để Z3 giải symbolic 32 byte input.

- **Mục tiêu**: tìm `body` 32 byte sao cho `L3m0n{body}` → `Access Granted`.
- **"Lỗ hổng" của bài**: không phải memory corruption, mà là **hàm kiểm tra viết bằng
  VM + obfuscation**; toàn bộ phép biến đổi (kể cả 4 vòng trộn) **khả nghịch**, nên chỉ
  cần mô hình hoá trung thực là giải được mà không cần brute force.
- **Kết quả**: `L3m0n{0d2bbd654d34219219e49382f2171cea}`

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage ban đầu

```bash
file yolo.png
# JPEG image data, JFIF standard 1.01, progressive, 1122x1402, 3 components
sha256sum yolo.png
# c54b566b82df4d58742d924bb8cc664540f00d44061cd4c12a34561e09b3278e

binwalk yolo.png
# 0        0x0      JPEG image data, JFIF standard 1.01
# 104470   0x19816  ELF, 64-bit LSB shared object, AMD x86-64

dd if=yolo.png of=src/emulason bs=1 skip=104470     # 14536 byte
file src/emulason
# ELF 64-bit LSB pie executable, x86-64, stripped
checksec --file=src/emulason
# Partial RELRO | No canary | NX | PIE | No symbols
```

Đuôi `.png` là để đánh lừa: `file` báo JPEG, `binwalk` lộ ELF ở đuôi. Ảnh chỉ là
meme + chữ `emulaSON ✌️🌹` — không có stego, không có chữ ẩn.

### B. Cấu trúc `.rodata` và luồng `main` (0x10d0)

```
0x2004 "flag> "              0x200d "L3m0n{"
0x2014 "Access Denied"       0x2022 "Access Granted"
0x2031 key seed: "SON\x11\x22\x33DU"
0x2040 jump table: 17 entry int32 (offset so với 0x2040)
0x2084 "SON"                 0x20a0 digest đích 32 byte
0x20c0 bytecode: 1984 byte = 496 instruction x 4 byte
```

Trình tự kiểm tra:

```asm
; 0x10f0  ANTI-DEBUG
call ptrace(0 /*PTRACE_TRACEME*/, 0, 0, 0)
...
mov  rax, [0x2031]        ; "SON\x11\x22\x33DU"
setne dl                  ; dl = (ret+1 != 0) => 1 nếu KHÔNG bị trace
mov  al, dl
add  al, 0x52             ; 'R' nếu bị trace, 'S' nếu bình thường
mov  [rsp+0x80], rax      ; key giải mã bytecode (8 byte) ← bị đầu độc khi debug

; 0x1105  kiểm tra format
strncmp(argv[1], "L3m0n{", 6) == 0
strlen(argv[1]) == 0x27            ; 39 ký tự
argv[1][0x26] == '}'               ; body = argv[1]+6, đúng 32 byte

; 0x1163  nạp VM state
xmm0 = body[0:16]  -> [rsp+0x90]
xmm0 = body[16:32] -> [rsp+0xa0]   ; mem[0..31] = input
; [rsp+0x88] = reg0..reg7 (8 thanh ghi 8-bit, zeroed)
; [rsp+0xb0] = out[0..31] (zeroed), [rsp+0xd8] = error flag

; 0x11c0  VM interpreter, 496 instruction
; 0x12db  trộn 4 vòng T() trên out[]
; 0x1565  memcmp(ket_qua, 0x20a0, 32)
```

### C. Định dạng instruction & key tự biến đổi

```
op = (b0 ^ counter ^ key[b0 & 7]) & 0x1f          ; counter = 0..495
if op > 0x10: key[0] ^= 0xff; error ^= 1          ; opcode rác -> bật cờ lỗi
...
key[(b0+1) & 7] ^= (b1 + op) & 0xff
key[(b0+3) & 7] += b2
```

Hai điểm "chống dịch ngược" ở đây:

1. **Opcode phụ thuộc counter** ⇒ không thể copy instruction ra chỗ khác.
2. **Key được cập nhật từ chính instruction vừa giải mã** ⇒ chỉ cần sửa 1 byte
   bytecode (patch) là toàn bộ phần sau giải mã sai. Đây là tự-modifying decode key.

Bảng 17 opcode (suy ra từ jump table @0x2040):

| op | handler | ngữ nghĩa |
|----|---------|-----------|
| 0 | 0x14d1 | `reg[b1&7] = mem[b2&0x1f]` |
| 1 | 0x14b1 | `out[b1&0x1f] = reg[b2&7]` |
| 2 | 0x1491 | `reg[a] ^= reg[b]` |
| 3 | 0x1471 | `reg[a] += reg[b]` |
| 4 | 0x1503 | `reg[a] -= reg[b]` |
| 5 | 0x14f1 | `rol reg[a], b3` |
| 6 | 0x152c | `ror reg[a], b3` |
| 7 | 0x13ab | swap `reg[a], reg[b]` |
| 8 | 0x143a | `reg[a] ^= b3` |
| 9 | 0x1428 | `reg[a] += b3` |
| 10 | 0x1408 | `reg[a] = reg[b]` |
| 11 | 0x13de | `reg[a] = (reg[a]==reg[b])` |
| 12 | 0x144c | `reg[a] += 1` |
| 13 | 0x1258 | `reg[a] -= 1` |
| 14 | 0x145f | `reg[a] &= b3` |
| 15 | 0x12ba | HALT |
| 16 | 0x1270 | NOP |

### D. Phần trộn sau VM (0x12db–0x1539)

Với `H0 = out[0:16]`, `H1 = out[16:32]`:

```c
T(st, r)[i] = rol(st[i], ((r + i) % 7) + 1) ^ "SON"[(r + i) % 3];

s1 = T(H1, 0) ^ H0;
s2 = T(s1, 1) ^ H1;
s3 = T(s2, 2) ^ s1;
s4 = T(s3, 3) ^ s2;
digest = s3 || s4;          // memcmp với 0x20a0
```

Chú ý: index là `ebx + rdi` = `round + i`, **không phải** `round*16 + i` — đây là chỗ
dễ sai nhất khi dịch lại bằng tay (đã mất thời gian vì nó).

**Vì sao ăn được**: mọi phép trong `T()` là `rol` và `xor` hằng số ⇒ song ánh trên
từng byte ⇒ toàn bộ chuỗi `s4..s1, H1, H0` suy ngược được từ `digest`:

```
s2 = s4 ^ T(s3,3);  s1 = s3 ^ T(s2,2)
H1 = s2 ^ T(s1,1);  H0 = s1 ^ T(H1,0)
```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

> *Đây là bài "reverse đúng nghĩa": không có lỗi tràn buffer, chỉ có obfuscation.
> Người ra đề kiểm tra xem ta có đủ kiên nhẫn dựng lại **máy ảo** thay vì đi tìm
> shortcut hay không.*

- 🎯 **Ý đồ cốt lõi**:
  - Tên bài `emulaSON` = **emulate + SON**; mô tả *"Are you winning Son??"* vừa là meme,
    vừa là hint: **"SON"** chính là magic/key xuất hiện khắp nơi — seed giải mã
    `"SON\x11\x22\x33DU"` và bảng XOR `"SON"` trong phần trộn. Không đọc kỹ hint này
    rất dễ đi sai hướng (tưởng phải lấy chữ trong ảnh).
  - Tác giả muốn người chơi: (1) phát hiện polyglot, (2) nhận ra đây là VM interpreter
    chứ không phải code kiểm tra tuyến tính, (3) **viết lại interpreter** thay vì dịch
    tay 496 instruction, (4) nhận ra phép biến đổi khả nghịch / giải bằng SMT.
  - Các lớp phòng thủ được cài có chủ đích: `ptrace(PTRACE_TRACEME)`, opcode XOR theo
    counter, key tự biến đổi theo instruction, cờ lỗi âm thầm (`Access Denied` chứ không
    crash) — tất cả nhằm làm **debugger và patch trở nên vô dụng**.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. **Tên file `yolo.png` + chữ trong ảnh**: dễ lao vào `zsteg`/`steghide`/`pngcheck`.
     Thực tế ảnh là JPEG, và payload nằm ở **đuôi file** (ELF), do `binwalk` chỉ ra.
  2. **Chạy dưới gdb**: binary vẫn in `Access Denied`, không crash, không log — vì
     key giải mã đổi từ `'S'` sang `'R'` khi bị trace, VM chạy rác. Rất dễ kết luận sai
     là "mình giải mã opcode sai" trong khi code của mình đúng.
  3. **16 vs 17 opcode**: bảng có entry 16 trỏ về chính tail loop → NOP "ẩn"; nếu chỉ
     map 0..15 thì bytecode sẽ lệch ở nhiều instruction.
  4. **`round*16 + i`**: công thức "tự nhiên" khi viết lại `T()` — sai; đúng là
     `round + i`. Sai chỗ này thì digest sai 100% dù VM đúng.
  5. **Patch binary**: vì key phụ thuộc nội dung instruction, patch opcode/bytecode để
     "bỏ qua kiểm tra" sẽ phá luôn các instruction sau ⇒ không có shortcut kiểu NOP jump.

- ⚡ **Intended vs Unintended**:
  - **Intended**: emulator + nghịch đảo phần trộn + symbolic (Z3) — đúng đường bài ra.
  - **Unintended khả dĩ**: dùng `unicorn`/`angr` chạy trực tiếp hàm kiểm tra với 32 biến
    symbolic rồi giải; hoặc hook `memcmp` + tìm preimage bằng cách brute từng byte *nếu*
    VM chỉ so sánh từng ký tự (bài này không cho: VM băm trộn toàn cục ⇒ không có oracle
    từng byte). Cách dùng LD_PRELOAD hook `memcmp` chỉ giúp **validate** emulator, không
    giúp đoán flag.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Carve payload**: `binwalk` → `dd skip=104470` → `src/emulason`.
2. **Đọc `.rodata`**: lấy `TARGET` (0x20a0), seed key (0x2031), bảng `"SON"` (0x2084),
   bytecode (0x20c0, 496×4).
3. **Dịch interpreter** (`solve.py::emu`): 17 opcode, key cập nhật sau mỗi instruction,
   `op > 0x10` ⇒ cờ lỗi.
4. **Validate emulator với binary thật**:
   - Patch 5 byte tại `0x10f0` (`call ptrace` → `xor eax,eax; nop×3`) trên **bản copy**
     để vô hiệu anti-debug.
   - `gdb` break tại `0x12db` (ngay sau VM) → đọc `[rsp+0xb0]` (out), `[rsp+0x88]` (regs),
     `[rsp+0x80]` (key) → so khớp tuyệt đối với emulator.
   - Hoặc hook `memcmp` bằng `LD_PRELOAD` để so digest cuối (không cần patch).
5. **Nghịch đảo phần trộn** (`mix_inverse`) → output buffer VM bắt buộc phải sinh:
   `dc5d06917bdef70eeb90fffebc3fb51fcf2aa48db67ba521d4a0a5f764ccf3a9`.
6. **Symbolic VM**: chạy lại 496 instruction với `BitVec(8)` cho 32 byte input,
   thêm ràng buộc `out[i] == required[i]` và printable ASCII (0x20..0x7e) → Z3 ra ngay
   một nghiệm duy nhất về mặt thực dụng.
7. **Xác nhận bằng chính binary gốc**:
   ```
   ./src/emulason 'L3m0n{0d2bbd654d34219219e49382f2171cea}'   -> Access Granted (rc=0)
   ./src/emulason 'L3m0n{0d2bbd654d34219219e49382f2171ceb}'   -> Access Denied  (rc=1)
   ```

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/reverse/emulaSON
/usr/bin/python3 solve.py       # emulator + mix_inverse + Z3 symbolic
```
Toàn bộ code trong `./solve.py` (emu / mix_concrete / mix_inverse / solve_body).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{0d2bbd654d34219219e49382f2171cea}
```

Bằng chứng: `./src/emulason 'L3m0n{0d2bbd654d34219219e49382f2171cea}'` → `Access Granted`,
exit code 0; flag lưu tại `./flag.txt` (không có newline cuối).

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - Nhận dạng polyglot bằng `binwalk` trước khi kết luận "file ảnh là stego".
  - Reverse một VM: đọc jump table → map opcode → **viết interpreter** thay vì dịch tay.
  - Obfuscation kiểu "opcode XOR counter + key self-modifying" thực chất chỉ là một hàm
    giải mã; chỉ cần mô phỏng đúng thứ tự cập nhật key.
  - Anti-debug bằng `PTRACE_TRACEME` + thay đổi dữ liệu bí mật ⇒ khi debug phải patch
    call đó (hoặc hook `ptrace`) trước, nếu không mọi kết quả đều vô nghĩa.
  - Phép trộn kiểu `rol`+`XOR` (ARX) là **song ánh** ⇒ luôn thử nghịch đảo trước khi
    nghĩ tới brute force.
- 🛠️ **Công cụ**: `binwalk`, `objdump`, `gdb` (pwndbg), `LD_PRELOAD` hook `memcmp`,
  emulator Python tự viết, Z3 `BitVec`.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Giả định index của `T()` là `round*16+i` ⇒ digest sai, mất thời gian debug lại VM.
  - Quên nạp `mem = body` khi mô phỏng ⇒ output sai nhưng "trông hợp lý".
  - Debug khi chưa vô hiệu `ptrace` ⇒ binary im lặng `Access Denied`.
  - Bài học phương pháp: **validate từng tầng** (out buffer sau VM, rồi mới digest cuối)
    thay vì chỉ so kết quả cuối cùng.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá lỗi triệt để** (nếu đây là sản phẩm thật):
  - Không dùng "client-side check + hằng số so sánh" để bảo vệ bí mật: mọi thứ nằm
    trong binary đều có thể mô phỏng/nghịch đảo. Bí mật phải ở **server**, kiểm tra
    bằng so sánh hằng-thời-gian (constant-time compare) trên giá trị do server giữ.
  - Không dựa vào `memcmp` + digest nhúng: thay bằng HMAC/KDF có salt server-side.
- 🔒 **Defense-in-depth** (nếu vẫn cần obfuscation):
  - Anti-debug chỉ nên là **một lớp phát hiện**, không phải lớp bảo mật: kết hợp
    integrity check (hash code section), obfuscation đa tầng, và telemetry.
  - Tránh "silent deny" khi bị can thiệp — nên log/telemetry để phát hiện phân tích,
    nhưng đừng để quyết định đúng/sai phụ thuộc vào một byte key dễ bị patch.
  - Với VM/bytecode: ký bytecode (signature) và kiểm tra trước khi chạy; nếu bytecode
    bị sửa, từ chối rõ ràng thay vì chạy tiếp với key đã lệch.
