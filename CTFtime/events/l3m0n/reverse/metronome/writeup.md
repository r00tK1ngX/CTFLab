---
title: "Metronome"
ctf_event: "L3m0nCTF 2026"
category: "reverse"
difficulty: "Medium"
points: 227
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3M0N{it_ticks_because_it_watches_itself_3087}"
tags: [reverse, keygen, feistel, anti-debug, rdtsc, self-checksum, xorshift]
---

# 🚩 [WRITEUP] Metronome (REVERSE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Binary kiểm tra **licence 16 ký tự** bằng một **Feistel 4 vòng** trên 2 qword, với table khoá
> được sinh từ **FNV-1a64 băm chính mã của nó** (self-checksum) + chống debug `ptrace` +
> chống single-step bằng `rdtsc`. Vì Feistel khả nghịch và table tính lại được từ file, ta
> **nghịch đảo trực tiếp** để keygen licence, rồi giải mã calibration record chứa flag.

- **Mục tiêu**: tìm licence 16 ký tự để binary in "calibration record" (chứa vendor token).
- **Kỹ thuật chính**: keygen bằng nghịch đảo Feistel; tránh mọi patch (self-checksum sẽ phá).
- **Kết quả**: licence `QJGF5CBFPQ-BN4Q6` → `L3M0N{it_ticks_because_it_watches_itself_3087}`
  (227 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage

```bash
file src/metronome
# ELF 64-bit LSB executable, x86-64, stripped, non-PIE
checksec --file=src/metronome
# Partial RELRO | No canary | NX | No PIE | FORTIFY
strings -n 5 src/metronome
# licence key: / METRONOME: licence accepted / length rejected / rejected / escapement fault
./src/metronome AAAAAAAAAAAAAAAA     # METRONOME: licence rejected
```

### B. Luồng `main` @0x401591

```asm
call ptrace(PTRACE_TRACEME, 0,0,0)   ; == -1 -> "escapement fault", rc 2      [ANTI-DEBUG]
strncpy(buf, argv[1], 63); strcspn(buf, "\r\n")
strlen(buf) != 16 -> "licence length rejected"
call 0x40136e                        ; sinh 4 qword table (phu thuoc self-hash)
call 0x4012cd(licence, table) != 0 ? call 0x4014aa(licence) : "licence rejected"
```

### C. Init table @0x40136e — tự băm mã của chính mình

```asm
rdtsc -> t0
call 0x401325              ; FNV-1a64 tren code [0x401236, 0x401320)  (234 byte)
rdtsc -> t1
if (t1 - t0) > 0x2faf080   ; 50,000,000 cycles
    seed ^= 0xdeadbeefcafebabe
```
- Vùng hash **bao gồm** các hàm `rol`, `mix`, Feistel và validator ⇒ **patch validator là tự phá
  keygen** (seed đổi). Nhưng vùng hash **không** chứa lệnh `ptrace` @0x4015b9, nên patch
  anti-debug thì table không đổi.
- Vòng sinh table:
  ```
  A = A * 0x9e3779b97f4a7c15 ; A ^= 0xa5a5a5a55a5a5a5a ; A ^= A >> 31
  t_i = ((rcx + A) ^ seed) * 0xd6e8feb86659fd93 ; t_i ^= t_i >> 32
  rcx += 0x6a09e667f3bcc909     ; dung khi rcx == 0xa827999fcef32424
  ```
  Điểm tinh quái: `0x6a09e667f3bcc909 * 4 = 0x1a827999fcef32424` ⇒ low 64 bit đúng bằng hằng so
  sánh ⇒ loop chạy **đúng 4 vòng**. Nhìn qua tưởng vòng lặp vô hạn (tôi đã phải kiểm tra bằng
  số học để chắc chắn).
- Với binary này: `seed = 0xf3786730746388ee`,
  `table = [0x433b39e602697a19, 0x7b3b786e464ae8a8, 0x5709102f0bab2f2e, 0x6e19c393218e9f9e]`.

### D. Validator @0x4012cd + Feistel @0x401280

```
a = lic[0:8] ; b = lic[8:16]
for i in 0..3:
    h = mix(b + table[i])
    (a, b) = (b, a ^ h)
return a == 0xf23f6e20f23a6744 && b == 0x4dd1e5f839ad80e6
```
`mix(x) = ((x * 0x9e3779b97f4a7c15) rol 29) * 0xbf58476d1ce4e5b9 rol 32` (splitmix64-style).

**Điểm gãy**: đây là Feistel network chuẩn ⇒ **khả nghịch**:
```
b_prev = a_next
a_prev = b_next ^ mix(a_next + table[i])
```
Nghịch đảo từ (target_a, target_b) qua 4 vòng ⇒ licence gốc. Không cần brute, không cần patch.

### E. In record @0x4014aa

```
state = hash_licence(lic)      ; FNV-ish: rdx = (byte ^ rax) * 0x100000001b3 ; rax = rdx ^ (rdx>>29)
n = 137                        ; qword @0x4020b0
moi 8 byte: state = xorshift64(state); r = state * 0x2545f4914f6cdd1d
out[i] = record[0x4020c0 + i] ^ ((r >> (8*(i%8))) & 0xff)
```
Record 137 byte nằm gọn trong `.rodata` (0x4020c0..0x402148).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Thiết kế **keygen-able**: Feistel nghịch đảo được ⇒ người giải giỏi sẽ **viết lại bằng Python
    để keygen**, không patch, không brute. Đây là bài "reverse đúng nghĩa" cho khoá.
  - Cài **3 lớp chống phân tích tích cực**: `ptrace(PTRACE_TRACEME)` (chặn gdb), `rdtsc` timing
    (>50M cycles ⇒ seed sai, chặn single-step/emulator chậm), và **self-checksum** FNV trên
    code validator (chặn patch "return 1").
  - Chủ đề "metronome / precision timing rack" khớp hoàn toàn kỹ thuật: `rdtsc`, "escapement
    fault", 4 "tick" của Feistel, và câu flag *"it ticks because it watches itself"* = tự băm
    chính mình.
  - Flag chứa `L3M0N` (chữ HOA) dù brief ghi `L3m0n` — tác giả cố tình (hoặc sơ suất) để token
    khác format; ai tự "chuẩn hoá" về lowercase sẽ nộp sai.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. **Patch để bypass**: NOP `ptrace` thì chạy được, nhưng patch validator (`jne/jmp`) sẽ đổi
     seed ⇒ licence đúng cũng sai. Phải hiểu self-checksum.
  2. **Chạy gdb**: fail ngay ở `ptrace`, và nếu patch `ptrace` thì timing check vẫn có thể trip
     khi single-step qua vùng hash.
  3. **Tưởng vòng lặp table vô hạn**: `cmp rcx, r8` với `rcx += r9` trông như vòng lặp khổng lồ;
     thực tế `4*r9 == r8` nên chỉ 4 vòng. Bỏ cuộc ở đây là mất bài.
  4. **Đi brute licence**: 16 ký tự ⇒ không gian vô hạn; chỉ keygen mới đúng.
  5. **Đoán record là plaintext**: record bị XOR keystream; đọc thẳng .rodata chỉ ra bytes rác.
  6. **Format flag**: token là `L3M0N{...}`; nộp `L3m0n{...}` (theo brief) sẽ bị từ chối.

- ⚡ **Intended vs Unintended**:
  - **Intended**: hiểu Feistel ⇒ nghịch đảo ⇒ keygen licence ⇒ chạy binary lấy record.
  - **Unintended (mình dùng)**: mô phỏng luôn cả **record decryption** trong Python (hash licence
    + xorshift64*) — không cần chạy binary; và dùng binary để **xác nhận chéo**.
  - Unintended khác: patch `ptrace` (không ảnh hưởng self-hash) rồi… vẫn cần licence đúng, nên
    không có đường tắt thật.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Đọc cấu trúc**: main @0x401591 → 0x40136e (init table) → 0x4012cd (Feistel check) →
   0x4014aa (record decrypt) → printf @0x402008 (`"METRONOME: licence accepted\n%s\n"`).
2. **Băm lại seed**: FNV-1a64 trên `file[0x1236:0x1320]` = 234 byte ⇒ `0xf3786730746388ee`
   (file offset = vaddr − 0x400000 vì binary non-PIE, khớp `readelf -S`).
3. **Sinh table** 4 qword bằng đúng công thức 0x4013f0; kiểm tra `rcx_end == 0xa827999fcef32424`.
4. **Nghịch đảo Feistel** từ `(0xf23f6e20f23a6744, 0x4dd1e5f839ad80e6)`:
   `for i in 3..0: (a,b) = (b ^ mix(a, table[i]), a)` ⇒ `a0||b0` = `QJGF5CBFPQ-BN4Q6`.
5. **Giải mã record**: `state = hash_licence(lic)` → xorshift64* mỗi 8 byte → XOR 137 byte
   record @0x4020c0 ⇒ "TIMING RACK CALIBRATION RECORD … vendor token: L3M0N{...}".
6. **Xác nhận độc lập**: `./src/metronome 'QJGF5CBFPQ-BN4Q6'` → `licence accepted` + token
   (rc 0). Mô phỏng Python và binary cho **cùng** chuỗi.
7. **Nộp**: `POST /api/v1/challenges/attempt` + `CSRF-Token` → `correct`, 227 TRP.

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/reverse/metronome
python3 solve.py
# [*] self-hash seed (rdi) = 0xf3786730746388ee
# [*] table: 0x433b39e602697a19 0x7b3b786e464ae8a8 0x5709102f0bab2f2e 0x6e19c393218e9f9e
# [+] licence = 'QJGF5CBFPQ-BN4Q6' (16 ky tu)
# [+] FLAG: L3M0N{it_ticks_because_it_watches_itself_3087}
```
`solve.py`: `fnv1a64` → `build_table` → `keygen` (nghịch đảo Feistel) → `decrypt_record`
(hash + xorshift64*) → **chạy binary để verify**.

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3M0N{it_ticks_because_it_watches_itself_3087}
```

Bằng chứng:
```
licence : QJGF5CBFPQ-BN4Q6
binary  : ./metronome 'QJGF5CBFPQ-BN4Q6'
          METRONOME: licence accepted
          TIMING RACK CALIBRATION RECORD
          chassis licence accepted, escapement nominal
          vendor token: L3M0N{it_ticks_because_it_watches_itself_3087}
submit  -> {"status":"correct","l3mon":{"value":227,"solves":118}}   HTTP 200
```

---

## 06. KIẾN THỨC & BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - **Feistel ⇒ luôn nghịch đảo được**: `(a,b) -> (b, a^F(b))`; giải bằng 1 dòng vòng lặp ngược.
    Gặp "hash" 2 chiều trong check licence, hãy thử nhìn xem có phải Feistel không.
  - **Self-checksum** (băm chính code) là hàng rào chống patch; muốn patch phải băm lại và sửa
    hằng số, còn keygen thì **không cần patch gì**.
  - `rdtsc` delta check là anti-single-step/anti-emulator rẻ tiền; cần biết để không mất thời
    gian khi debug.
  - Loop bound giấu trong hằng số tích luỹ (`4*r9 == r8`) — luôn kiểm tra số học trước khi kết
    luận "vòng lặp vô hạn".
- 🛠️ **Công cụ**: objdump + đọc tay; Python để keygen; binary để verify chéo.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Định patch validator (self-checksum sẽ phá key).
  - Tưởng loop table vô hạn.
  - Tự đổi `L3M0N` → `L3m0n` theo brief (nộp sẽ sai).

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để** (nếu đây là sản phẩm thật):
  - Không xác thực licence bằng **thuật toán đối xứng nhúng trong binary**: mọi check offline
    đều keygen được. Dùng chữ ký số (Ed25519/RSA) verify bằng public key — không thể keygen.
  - Không derive "khoá" từ hash code của chính binary (security by obscurity); nếu cần integrity
    thì dùng chữ ký + OS-level attestation.
- 🔒 **Defense-in-depth**:
  - Bind licence với hardware/fingerprint + server-side activation, thêm expiry và revocation.
  - Anti-debug/timing/self-checksum chỉ nên là lớp **làm chậm**, không phải lớp bảo mật.
  - Không nhúng bí mật (token/flag) dạng XOR-keystream trong `.rodata`: keystream suy ra được từ
    licence hợp lệ; nếu record thật sự bí mật, phải lấy từ server sau khi xác thực.
