# 📝 RECON NOTES: metronome (REVERSE) — L3m0nCTF 2026

## 0. Nguồn
- Challenge id **74**, `Metronome`, Rev, dynamic TRP (245 → 227 TRP lúc nộp), 114 solves khi
  bắt đầu / 118 khi nộp.
- File: `src/metronome` (14552 B) — ELF64 stripped, non-PIE.
- Brief: rack đo thời gian, licence theo chassis, cần **licence 16 ký tự** để in
  "calibration record" (chứa authorization token).

## 1. Triage
```
file      : ELF 64-bit LSB executable, x86-64, stripped, non-PIE
checksec  : Partial RELRO | No canary | NX | No PIE | FORTIFY (__printf_chk)
strings   : "licence key: ", "METRONOME: licence accepted/length rejected/rejected",
            "METRONOME: escapement fault"
```
Chạy thử: `./metronome AAAAAAAAAAAAAAAA` → `licence rejected` (rc 1);
không arg → `licence key: ` + fgets; độ dài != 16 → `licence length rejected`.

## 2. Cấu trúc (main @0x401591)
```
0x4015b9  ptrace(PTRACE_TRACEME,0,0,0); nếu trả -1 -> "escapement fault" (rc 2)   [ANTI-DEBUG]
0x4015c9  strncpy(buf, argv[1], 63); buf[63]=0; strcspn(buf, "\r\n") -> cắt
0x401602  strlen(buf) == 16 ? tiếp : "licence length rejected"
0x401688  call 0x40136e(buf_at_rsp)        ; sinh 4 qword table
0x401695  call 0x4012cd(licence, table)    ; Feistel 4 vong + so 2 hang so
0x4016a3  call 0x4014aa(licence)           ; in calibration record (chua flag)
```

### 2.1 Init table — 0x40136e (tự băm CHÍNH MÃ CỦA MÌNH)
```
rdtsc -> t0 ; call 0x401325 (FNV-1a64) ; rdtsc -> t1
if (t1 - t0) > 0x2faf080 (50,000,000 cycles) -> seed ^= 0xdeadbeefcafebabe   [TIMING CHECK]
```
`0x401325` = FNV-1a64 trên **234 byte code** `[0x401236, 0x401320)` — nghĩa là seed phụ thuộc
vào chính các hàm `rol`, `mix`, Feistel và validator. Patch validator ⇒ seed đổi ⇒ licence cũ
sai. (Vùng hash **không** chứa lệnh `ptrace` @0x4015b9, nên patch anti-debug thì table giữ nguyên.)

Vòng sinh table @0x4013f0:
```
A = A * 0x9e3779b97f4a7c15 ; A ^= 0xa5a5a5a55a5a5a5a ; A ^= A >> 31
rdx = (rcx + A) ^ seed ; rdx *= 0xd6e8feb86659fd93 ; rdx ^= rdx >> 32
store rdx ; rcx += 0x6a09e667f3bcc909 ; until rcx == 0xa827999fcef32424
```
Chú ý: `0x6a09e667f3bcc909 * 4 = 0x1_a827999_fcef32424` → low 64 bit đúng bằng hằng so sánh
⇒ vòng lặp chạy **đúng 4 lần** (mẹo "loop bound" bằng hằng số tích luỹ). Với seed
`0xf3786730746388ee`, table = `433b39e602697a19 7b3b786e464ae8a8 5709102f0bab2f2e 6e19c393218e9f9e`.

### 2.2 Validator — 0x4012cd + Feistel 0x401280
```
0x4012cd: [rsp+8] = lic[0:8]; [rsp] = lic[8:16]
          call 0x401280(a=&lic[0:8], b=&lic[8:16], table)
          return ([rsp+8] == qword@0x4020a0) && ([rsp] == qword@0x4020a8)
```
Feistel 4 vong (mỗi vòng 1 qword của table):
```
for i in 0..3:
    h = mix(b + table[i])
    (a, b) = (b, a ^ h)
mix(x) = ((x * 0x9e3779b97f4a7c15) rol 29) * 0xbf58476d1ce4e5b9 rol 32  (kiểu splitmix64)
```
Hai hằng số đích: `0xf23f6e20f23a6744` (0x4020a0), `0x4dd1e5f839ad80e6` (0x4020a8).

Feistel **khả nghịch**: `b_prev = a_next`, `a_prev = b_next ^ mix(a_next + table[i])`.
Nghịch đảo 4 vòng → `lic = a0||b0` = **`QJGF5CBFPQ-BN4Q6`** (16 ký tự, printable).
⇒ Không cần patch, không cần brute — keygen trực tiếp.

### 2.3 In record — 0x4014aa
```
state = hash_licence(lic)     ; 0x401428: FNV-ish, mỗi byte: rdx=(ch^rax)*0x100000001b3; rax=rdx^(rdx>>29)
n = qword@0x4020b0 = 137      ; do dai record
moi 8 byte: state = xorshift64 (>>12, <<25, >>27); r = state * 0x2545f4914f6cdd1d
out[i] = record[0x4020c0 + i] ^ ((r >> (8*(i%8))) & 0xff)
```
Record 137 byte @0x4020c0 (nằm gọn trong .rodata, size 0x149 → kết thúc đúng 0x402148).

## 3. Kết quả
```
licence : QJGF5CBFPQ-BN4Q6
record  : TIMING RACK CALIBRATION RECORD
          chassis licence accepted, escapement nominal
          vendor token: L3M0N{it_ticks_because_it_watches_itself_3087}
```
Xác nhận bằng binary thật: `./metronome 'QJGF5CBFPQ-BN4Q6'` → `licence accepted` + record
(rc 0). Token **viết HOA `L3M0N`** trong record dù brief ghi `L3m0n` — nộp đúng chuỗi binary in
ra và được chấp nhận.

## 4. Nộp & xác nhận (server-side)
```
POST /api/v1/challenges/attempt {"challenge_id":74,"submission":"L3M0N{it_ticks_because_it_watches_itself_3087}"}
-> {"status":"correct","l3mon":{"value":227,"solves":118,...}}   HTTP 200
```

## 5. Bẫy / ghi chú
- `ptrace(PTRACE_TRACEME)` ⇒ chạy dưới gdb bị "escapement fault" ngay (rc 2, không crash).
- Timing check `rdtsc` 50M cycles ⇒ single-step qua vùng 0x401325..0x40138b cũng làm seed sai.
- Self-checksum FNV trên chính code ⇒ patch validator (0x4012cd..) là tự phá key; nhưng patch
  `ptrace` @0x4015b9 thì **không** ảnh hưởng hash.
- Vòng lặp table dừng theo hằng tích luỹ (4*v9 == v8) — nếu đoán "loop vô hạn" sẽ bỏ cuộc sai.
- Flag trong record là `L3M0N{...}` (chữ hoa) — đừng tự "sửa" thành `L3m0n{...}`.
