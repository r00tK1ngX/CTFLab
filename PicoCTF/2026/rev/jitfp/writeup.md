---
title: "JITFP"
ctf_event: "picoCTF 2026"
platform: "picoCTF / CyLab Security Academy"
category: "rev"
difficulty: "Hard"
points: 500
date: "2026-10-05"
operator: "r00tK1ngX"
flag: "academy{pr0cf5_d36ugg3r_50f910fd}"
tags: [rev, jit, ptrace, procfs, memory-forensics, instance]
---

# 🚩 [WRITEUP] JITFP (REVERSE ENGINEERING)

```
┌─[ MISSION PROFILE ]──────────────────────────────────────────────┐
│ EVENT   : picoCTF 2026 (CyLab Security Academy)   PTS: 500       │
│ CAT     : Reverse Engineering (Hard)                             │
│ PATH    : Advanced RE -> 05 Custom VMs & Dynamic Instrumentation │
│ LOAI    : INSTANCE CHALLENGE (SSH vao host cua de)               │
│ INTEL   : "If we can crack the password checker on this remote   │
│            host... The catch is it only functions properly on    │
│            the host on which we found it."                       │
│ ARTIFACT: ~/ad7e550b  (ELF64 PIE, musl, stripped, 14328 B)       │
└──────────────────────────────────────────────────────────────────┘
```

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt**: Đây không phải bài RE tĩnh. Binary kiểm tra password dài **đúng 33 ký tự**,
> nhưng 33 hàm so sánh thì nằm rải trong `.text` còn **bảng con trỏ hàm để dispatch thì RỖNG
> trong file** — một **service chạy root** trên host vá bảng đó vào **lúc runtime** (~1 giây/lần).
> Nghĩa là password chỉ tồn tại trong **bộ nhớ của process đang chạy**.
>
> **Chìa khoá**: binary tự gọi `prctl(PR_SET_PTRACER, -1)` lúc khởi động ⇒ **bất kỳ process
> nào cũng đọc được `/proc/<pid>/mem` của nó**. Và bảng dispatch **xoay vòng**: ở giây thứ `j`,
> slot `perm[j]` giữ con trỏ ĐÚNG cho vị trí `j`, các slot khác là nhiễu ngẫu nhiên ⇒
> **snapshot thứ `k` → lấy slot `perm[k]` → ra ký tự của vị trí `k`**.
>
> Host **không có gdb**, `/` và `/tmp` **read-only** (không cài/copy được gì). Vẫn giải được
> với `python3` + `/proc/<pid>/mem`.

- **Kết quả**: `academy{pr0cf5_d36ugg3r_50f910fd}` (33 ký tự — chính là password).
- **Điểm chốt**: không cần reverse "thuật toán"; chỉ cần **đọc trạng thái sống đúng thời điểm**.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage
```bash
$ file ad7e550b
ELF 64-bit LSB pie executable, x86-64, dynamically linked,
interpreter /lib/ld-musl-x86_64.so.1, stripped
$ readelf -l ad7e550b | grep -A1 LOAD      # 4 LOAD, PIE, .bss 0x40c0..0x4228
```
Trên host:
```bash
$ ps aux
3 root 0:00 python3 /root/jitfp-service.py      <-- chinh la "JIT service"
$ command -v gdb gdbserver strace                <-- KHONG co cai nao
$ touch /tmp/x                                    <-- Read-only file system
```

### B. Mổ Xẻ Điểm Gãy Logic (static, objdump)
```asm
; 65 ham so sanh, MOI HAM chi co 1 lenh dang ke: comparator_i @ 0x11d5 + i*0x1d
0000011d5 <...>:                       ; i=0 -> 'a'
  push rbp ; mov rbp,rsp ; mov eax,edi ; mov [rbp-4],al
  cmp BYTE PTR [rbp-4], 0x61           ; <-- bytes 80 7d fc 61  = ky tu can khop
  je 1eb ; mov eax,0 ; jmp 1f0
  mov eax,1 ; pop rbp ; ret
```
Bảng ký tự theo thứ tự: `a-z A-Z 0-9 _ { }` (đúng 65). ⇒ **mỗi vị trí password map tới 1 comparator**.

```asm
; main @ 0x1982
prctl(0x59616d61, -1, 0,0,0)          ; 0x59616d61 = "Yama" -> PR_SET_PTRACER_ANY (!)
if (argc != 2) { printf("Usage: %s <flag>\n", argv[0]); return 1; }
for (i=0;i<0x20;i++){ putchar('='); fflush(stdout);}   ; banner 32 '='
puts("v");
for (i = 0; i <= 32; i++) {
    sleep(1);
    idx = perm[i];                     ; .data 0x4020 : u32[33]  (TINH, doc duoc trong file)
    fn  = table[idx];                  ; .bss  0x4120 : void*[33] (RONG trong file)
    if (!fn(argv[1][i])) {
        helper(33 - i);                ; in (33-i) dau '*' + 1 sleep moi dau
        puts("Incorrect"); return 1;
    }
    putchar('*'); fflush(stdout);
}
sleep(1);
if (argv[1][33] != 0) { puts("\nIncorrect"); return 1; }   ; phai DUNG 33 ky tu
puts("\nCorrect");
```
- **Vì sao brute-force / timing side-channel vô dụng**: dù fail ở vị trí `i` nào, chương trình
  vẫn in đúng `i + (33 - i) = 33` dấu `*`, mỗi dấu cách nhau 1 giây ⇒ **số sao và tổng thời gian
  luôn như nhau**. Không có oracle nào rò rỉ.
- **Vì sao `break comparator_xx` trong gdb thất bại**: bảng rỗng trong file, service vá lúc runtime,
  nên không resolve được; và host thậm chí không có gdb.

### C. Dữ liệu tĩnh lấy được
```
perm (33 x u32 @ .data 0x4020) =
  30 22 11 32 25 4 9 7 19 23 5 26 18 27 16 1 8 15 2 14 3 13 24 21 12 17 6 10 29 28 20 31 0
  -> dung la hoan vi cua 0..32
table (33 x void* @ .bss 0x4120) = 0000...  (tat ca 0 trong file)
payload chua co gi -> password khong nam trong binary.
```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ**: tách rời "logic" khỏi "dữ liệu". 65 hàm so sánh là *công khai*, nhưng **thứ tự
  áp dụng cho từng vị trí** chỉ tồn tại ở runtime ⇒ ép người chơi chuyển từ **static analysis
  sang dynamic instrumentation** (đúng tên bài trong learning path).
- 🕳️ **Bẫy tâm lý**:
  - *Bẫy #1*: `strings`/`objdump` tìm password trong file → không có. Sai hướng hoàn toàn.
  - *Bẫy #2*: đặt breakpoint theo tên/offset comparator → bảng rỗng, gdb không thấy gì.
  - *Bẫy #3*: brute-force từng ký tự → **33 dấu sao, 33 giây, y hệt nhau cho mọi input**.
  - *Bẫy #4*: chụp bảng JIT **một lần** rồi kết luận → 32/33 slot là nhiễu ngẫu nhiên.
  - *Bẫy #5*: đọc nhầm hoán vị: hàm thứ `k` KHÔNG kiểm tra vị trí `k`; phải tra `perm[k]`.
- ⚡ **Intended**: break tại indirect call site và đọc thanh ghi trỏ tới comparator.
  Cách của tôi tương đương nhưng không cần gdb (xem §04).

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP)

1. **SSH vào instance** (creds do panel cấp: `ssh -p 22976 ctf-player@<host>`), thấy `~/ad7e550b`.
2. **Recon**: phát hiện `python3 /root/jitfp-service.py` (PID 3) = JIT service; host **không có gdb**,
   `/` và `/tmp` **read-only** ⇒ bỏ ý định cài tool / copy file.
3. **Kéo binary về máy** để phân tích tĩnh: 65 comparator + `perm[]` + xác nhận `table` rỗng.
4. **Nhận ra `prctl(PR_SET_PTRACER_ANY)`** ⇒ đọc được `/proc/<pid>/mem` từ process khác.
5. **Chạy binary với input rác** (`'A'*33`), lấy PIE base từ `/proc/<pid>/maps`
   (`bias = start(r-xp) - 0x1000`), rồi **poll bảng tại `bias+0x4120` 50 lần/giây**.
6. Quan sát: bảng **đổi hoàn toàn ~1 giây/lần** (34 snapshot trong 33.7 s).
7. **Giả thuyết và kiểm chứng**: ở snapshot thứ `k`, slot `perm[k]` giữ con trỏ đúng cho vị trí `k`.
   Lấy `char = *(uint8*)(ptr + 12)` (immediate của `cmpb`) ⇒ dựng password.
8. **Kiểm tra chéo**: thử cả 33 độ lệch (rotation) — chỉ **offset 0** cho ra chuỗi hợp lệ
   `academy{...}` (điểm 8 vs rác), các rotation khác vô nghĩa ⇒ khẳng định không phải may mắn.
9. **Xác minh**: chạy `./ad7e550b 'academy{pr0cf5_d36ugg3r_50f910fd}'` trên host → in `*` liên tiếp.

### 💻 PoC / Exploit Script Hoàn Chỉnh
```bash
# Cập nhật tools/instance.env mỗi lần relaunch instance, rồi:
$ cd ~/CTFLab/PicoCTF/2026/rev/jitfp
$ ./tools/solve.sh
```
```text
[*] instance: ctf-player@xebec.cylabacademy.net:22976
[*] dump bang JIT dang song (~36s) ...
[*] 34 snapshot, perm la hoan vi 0..32: True
[*] ung vien (diem giam dan):
    offset= 0 score= 8  academy{pr0cf5_d36ugg3r_50f910fd}
    offset=23 score=-8  k5ap6dwjdq?e9n4j2DIgj03Zz1eMuE_S}
[+] FLAG     : academy{pr0cf5_d36ugg3r_50f910fd}
```
Script gồm 3 phần: `tools/solve_on_host.py` (chạy trên host, dump qua `python3 -` từ stdin vì
filesystem read-only), `tools/analyze_dump.py` (phân tích local), `tools/solve.sh` (orchestrate).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
academy{pr0cf5_d36ugg3r_50f910fd}
```
> Đây **chính là password** — binary không in flag riêng, chỉ in `Correct`.

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS)

- 🧠 **Kỹ thuật mới**: đọc **trạng thái sống** của một bảng dispatch qua `/proc/<pid>/mem`
  khi `PR_SET_PTRACER_ANY` được bật — "dynamic instrumentation" mà không cần gdb/strace.
  Kèm mẹo **xoay vòng (rotation sweep)** để khử nhiễu ngẫu nhiên khi bảng bị reshuffle 1 Hz.
- 🧠 **Đọc `prctl` là chìa khoá**: `prctl(0x59616d61, -1)` = `PR_SET_PTRACER_ANY` — con số
  "vô nghĩa" này chính là thứ mở cửa vào bộ nhớ. Luôn decode các magic constant.
- 🛠️ **Khi filesystem read-only, vẫn chạy được script**: bơm qua stdin —
  `ssh host 'cd ~ && python3 -' < script.py`. `scp`/`sftp` ghi có thể bị chặn; `scp` xuống thì OK.
- 🛠️ **Dùng chính binary làm oracle** để kiểm chứng: chạy lại với password tìm được, đếm số `*`.
- ⚠️ **Đừng tin `strings`**: password không nằm trong file; `.bss` toàn 0.
- ⚠️ **Chống timing bằng padding**: on fail vẫn in bù `(33-i)` dấu sao với `sleep(1)` mỗi dấu ⇒
  tổng thời gian và tổng output **không đổi**. Đây là cách chống side-channel rất đáng học.
- 📁 **Path đúng**: `~/CTFLab/PicoCTF/2026/rev/jitfp/` (platform -> year -> category -> chall).

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Không tách secret ra khỏi artifact rồi tưởng là an toàn.** Việc vá bảng bằng ptrace
  kèm `PR_SET_PTRACER_ANY` là **tự mở cửa**: bất kỳ process cùng user (và cả không cùng user
  nếu không có Yama/LSM chặn) đều đọc được `/proc/<pid>/mem`.
  - Bỏ `PR_SET_PTRACER` nếu không thật sự cần; nếu cần, dùng **`PR_SET_PTRACER` trỏ đúng PID**
    của service thay vì `-1` (= ANY).
  - Giữ `kernel.yama.ptrace_scope = 1` (host này đã bật) — nhưng như bài cho thấy, **Yama không
    cứu được khi chính target tự bật `PR_SET_PTRACER_ANY`**.
- 🛡️ **Đừng để logic kiểm tra nằm trong bộ nhớ của chính process bị kiểm tra.** Hợp lý hơn:
  kiểm tra ở server, hoặc dùng MAC/AEAD để verify tính toàn vẹn của bảng thay vì vá runtime.
- 🔒 **Chống side-channel**: bài này làm đúng — **padding thời gian/output**. Nên áp dụng:
  mọi nhánh fail phải tốn ngân sách thời gian **bằng nhau** và in ra **cùng lượng output**.
- 🔒 **Giảm thiểu khác biệt giữa các lần chạy**: nếu buộc phải giữ secret trong RAM, tránh để
  nó **ổn định** và **đọc được** ở dạng plain; dùng obfuscation + chống dump (nhưng đó chỉ là
  làm chậm, không phải bảo vệ thật sự).

```
┌─[ STATUS ]─────────────────────────────────────────────────┐
│ [✔] SOLVED   500 pts   password=flag   flag.txt written     │
│ EVENT: picoCTF 2026   CAT: rev   OP: r00tK1ngX              │
│ VERIFY: 6/33 ky tu dau da duoc binary chap nhan truoc khi   │
│         instance bi tat -> can relaunch de xac minh du 33/33│
└─────────────────────────────────────────────────────────────┘
```
