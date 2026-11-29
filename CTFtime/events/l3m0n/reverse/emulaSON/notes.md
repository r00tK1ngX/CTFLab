# 📝 RECON NOTES: emulaSON (REVERSE) — l3m0nCTF

## 0. Nguồn
- Challenge: `emulaSON`, category Rev, mô tả: *"Are you winning Son??"*
- File: `https://play.l3m0nctf.xyz/files/.../yolo.png?token=...` (token của user_id 1256 / team 658)
- Đã tải: `src/yolo.png` — 119006 byte, sha256 `c54b566b82df4d58742d924bb8cc664540f00d44061cd4c12a34561e09b3278e`
- Flag format: `L3m0n{...}`

## 1. Triage file
```
file yolo.png  -> JPEG image data, JFIF 1.01, progressive, 1122x1402, 3 components
```
Đuôi `.png` nhưng thực chất là **JPEG**. Ảnh chỉ là meme "Are ya winning, son?"
(portrait + chữ `emulaSON ✌️🌹`) → không phải stego ảnh, không có chữ ẩn đáng kể.

```
binwalk yolo.png
0        0x0      JPEG image data, JFIF standard 1.01
104470   0x19816  ELF, 64-bit LSB shared object, AMD x86-64
```
⇒ Polyglot JPEG + ELF64. Carve:
```
dd if=yolo.png of=src/emulason bs=1 skip=104470   # 14536 byte
```

## 2. Triage binary
```
ELF 64-bit LSB pie executable, x86-64, stripped, dynamically linked
checksec: Partial RELRO / No canary / NX / PIE / No symbols
```
Strings đáng chú ý (.rodata):
```
0x2004 "flag> "
0x200b "\n"
0x200d "L3m0n{"
0x2014 "Access Denied"
0x2022 "Access Granted"
0x2031 "SON\x11\x22\x33DU"          <- key giải mã bytecode (8 byte, seed)
0x2040 jump table 17 entry (int32, offset so với 0x2040)
0x2084 "SON"
0x20a0 32 byte digest đích:
       58 f2 06 34 91 1f 20 4b ba f8 14 9a 18 ff d5 bf
       16 a0 ee c8 2c 3d 54 98 29 ee f3 4c 63 1e c3 15
0x20c0 bytecode: 0x2880-0x20c0 = 0x7c0 = 1984 = 496 * 4 byte
```
Kiến trúc: main @0x10d0.

## 3. Luồng main (đọc từ disasm)
1. `ptrace(PTRACE_TRACEME,0,0,0)` (0x10f0) — **anti-debug**.
   Kết quả trả về `r12`; `r12+1` → 0 nếu đang bị trace, 1 nếu bình thường.
   `al = (r12+1) + 0x52` → `'S'` (bình thường) hoặc `'R'` (bị trace)
   ⇒ qword tại `[rsp+0x80]` = `"SON\x11\x22\x33DU"` với byte đầu bị đổi
   `S`→`R`. Đây là **seed giải mã bytecode**: bị debug là sai toàn bộ chương trình
   ⇒ luôn `Access Denied` (im lặng, không báo lỗi).
2. Nếu `argc > 1`: `strncmp(argv[1], "L3m0n{", 6) == 0`, `strlen(argv[1]) == 0x27` (39),
   `argv[1][0x26] == '}'` ⇒ body = 32 byte tại `argv[1]+6`.
   Không có argv: `fgets(buf, 0x40, stdin)` sau prompt `"flag> "`, cắt `\n` bằng `strcspn`.
3. Copy 32 byte body vào `[rsp+0x90]` (mảng "memory" 32 byte), zero `[rsp+0x88]..`
   (8 thanh ghi 8-bit + buffer output 32 byte `[rsp+0xb0]` + control `[rsp+0xd0]` +
   error flag `[rsp+0xd8]`).
4. **VM interpreter** @0x11c0: chạy 496 instruction, mỗi instruction 4 byte
   `(b0,b1,b2,b3)` đọc từ 0x20c0.
5. Sau VM: trộn output 32 byte qua 4 vòng T() rồi `memcmp(ket_qua, 0x20a0, 32)`.
   Đúng ⇒ `puts("Access Granted")`, sai ⇒ `puts("Access Denied")`.

## 4. Định dạng instruction của VM
```
op = (b0 ^ counter ^ key[b0 & 7]) & 0x1f        ; counter = chỉ số instruction (0..495)
if op > 0x10: key[0] ^= 0xff; error ^= 1; r11 = 1   ; opcode rác -> đánh dấu lỗi
```
Sau mỗi instruction (kể cả opcode rác):
```
key[(b0+1) & 7] ^= (b1 + op) & 0xff      ; dùng r13 = b1 + opcode
key[(b0+3) & 7] += b2
```
⇒ Key tự biến đổi theo **nội dung instruction vừa giải mã** (self-modifying key):
patch 1 byte bytecode là hỏng toàn bộ phần sau → chống patch/static-edit.

Bảng opcode (jump table @0x2040, 17 entry 0..16):

| op | handler | ý nghĩa |
|----|---------|---------|
| 0  | 0x14d1 | `reg[b1&7] = mem[b2&0x1f]` (LOAD từ input) |
| 1  | 0x14b1 | `out[b1&0x1f] = reg[b2&7]` (STORE ra output) |
| 2  | 0x1491 | `reg[a] ^= reg[b]` |
| 3  | 0x1471 | `reg[a] += reg[b]` |
| 4  | 0x1503 | `reg[a] -= reg[b]` |
| 5  | 0x14f1 | `rol reg[a], b3` |
| 6  | 0x152c | `ror reg[a], b3` |
| 7  | 0x13ab | swap `reg[a], reg[b]` |
| 8  | 0x143a | `reg[a] ^= b3` |
| 9  | 0x1428 | `reg[a] += b3` |
| 10 | 0x1408 | `reg[a] = reg[b]` |
| 11 | 0x13de | `reg[a] = (reg[a] == reg[b])` |
| 12 | 0x144c | `reg[a] += 1` |
| 13 | 0x1258 | `reg[a] -= 1` |
| 14 | 0x145f | `reg[a] &= b3` |
| 15 | 0x12ba | HALT (ghi counter vào 0xd0, nhảy sang phần trộn) |
| 16 | 0x1270 | NOP |

Trạng thái VM: `reg[0..7]` = `[rsp+0x88]`, `mem[0..31]` = `[rsp+0x90]` (input),
`out[0..31]` = `[rsp+0xb0]`, `error` = `[rsp+0xd8]`.

## 5. Phần trộn sau VM (0x12db–0x1539)
`H0 = out[0:16]`, `H1 = out[16:32]`; `T(st, r)[i] = rol(st[i], ((r+i) % 7)+1) ^ "SON"[(r+i) % 3]`
```
s1 = T(H1, 0) ^ H0
s2 = T(s1, 1) ^ H1
s3 = T(s2, 2) ^ s1
s4 = T(s3, 3) ^ s2
digest = s3 || s4        ; memcmp với 0x20a0
```
Lưu ý: chỉ số là `ebx + rdi` = `round + i` (KHÔNG phải `round*16 + i`).
Toàn bộ XOR + rol ⇒ **khả nghịch** ⇒ từ digest đích suy ngược được `out[]` mà VM phải sinh ra.

## 6. Đường giải
1. `mix_inverse(0x20a0)` → output buffer VM cần sinh:
   `dc 5d 06 91 7b de f7 0e eb 90 ff fe bc 3f b5 1f cf 2a a4 8d b6 7b a5 21 d4 a0 a5 f7 64 cc f3 a9`
2. Mô phỏng VM bằng Python (đã verify từng bước với binary thật qua gdb sau khi patch
   `call ptrace` tại 0x10f0 thành `xor eax,eax; nop*3` để vô hiệu anti-debug).
3. Symbolic VM bằng Z3 (496 bước BitVec8, ràng buộc printable ASCII) → body.

## 7. Bẫy đã gặp (ghi lại để không lặp)
- Chạy dưới gdb mà không patch 0x10f0 ⇒ key='R' ⇒ VM chạy "rác" nhưng vẫn in
  `Access Denied`, không crash, không log ⇒ tưởng mình hiểu sai VM. **Phải patch anti-debug trước khi debug.**
- `binwalk`/`file` báo JPEG trong khi tên file là `.png`: đừng phí thời gian với `zsteg/steghide`.
- Trong `T()`, giả định index = `round*16+i` cho ra digest sai hoàn toàn; index thật = `round+i`
  (`lea esi,[rbx+rdi]`).
- Quên init `mem = list(body)` trong emulator ⇒ output lệch nhưng trông vẫn "hợp lý".
  Cách phát hiện: so sánh `[rsp+0xb0]` với gdb ngay sau VM (0x12db), không chỉ so digest cuối.

## 8. Kết quả
- body: `0d2bbd654d34219219e49382f2171cea`
- flag: `L3m0n{0d2bbd654d34219219e49382f2171cea}`
- Xác nhận: `./src/emulason 'L3m0n{...}'` → `Access Granted` (rc=0); đổi 1 byte cuối → `Access Denied`.
