# JITFP — notes / recon

```
Platform : picoCTF / CyLab Security Academy
Event    : picoCTF 2026        Cat: Reverse Engineering   Difficulty: Hard
Path     : "Advanced Reverse Engineering" -> Step 5/5 "Custom VMs and Dynamic Instrumentation"
Loai     : INSTANCE CHALLENGE (remote host + SSH)  -- KHONG phai bai tinh
Workdir  : ~/CTFLab/PicoCTF/2026/rev/jitfp
Status   : SOLVED -> flag.txt  (academy{pr0cf5_d36ugg3r_50f910fd})
```

## Description (từ portal)
> "If we can crack the password checker on this remote host, we will be able to infiltrate deeper
> into this criminal organization. The catch is it only functions properly on the host on which
> we found it."

## Cơ chế (tổng hợp từ recon công khai — cần xác minh lại trên binary thật)
- Binary 64-bit **PIE**, tên `jitfp`, kiểm tra password dài **đúng 33 ký tự**.
- Trong `.text` có **65 hàm so sánh tí hon**, mỗi hàm ứng với 1 ký tự trong
  `a-z A-Z 0-9 _ { }`. Mỗi hàm chỉ có 1 lệnh đáng kể:
  `cmpb $0xXX, -0x4(%rbp)` → bytes `80 7d fc XX`, với `0xXX` = ASCII ký tự mà vị trí đó phải có.
- Một **bảng con trỏ hàm 33 phần tử** ("JIT table") quyết định hàm nào kiểm tra vị trí nào.
  **Bảng này RỖNG trong file** — một **JIT service** trên host (được cho phép qua
  `prctl(PR_SET_PTRACER, -1)`) dùng **ptrace** vá con trỏ đúng vào bảng lúc runtime.
  ⇒ password chỉ tồn tại trong **trạng thái process đang chạy**, không nằm trong file.
- Có thêm một **mảng permutation tĩnh** (data section): mỗi vị trí input ↔ slot trong bảng.
  Hệ quả: hàm so sánh thứ `k` KHÔNG kiểm tra vị trí `k` — phải hoàn vị lại.
- JIT service **xoay bảng ~1 giây/lần** (khớp vòng `sleep(1)` của binary): chỉ slot đang
  được kiểm tra là đúng, các slot còn lại bị random hoá.

## Hướng giải (chọn 1)
### A. GDB — cách sạch, xác định (ưu tiên)
1. Chạy `./jitfp` dưới gdb, tìm lệnh **indirect call** (`call *%r..`) trong vòng kiểm tra.
2. `break *<addr của indirect call>` → mỗi lần dừng, con trỏ đích nằm trong thanh ghi call.
3. Đọc `cmpb` immediate tại `target + 12` (sau pattern `80 7d fc`) → ký tự mong đợi.
4. Ghi lại thứ tự hit `k` → hoàn vị bằng mảng `perm` tĩnh → dựng password 33 ký tự.
5. `echo '<pw>' | ./jitfp` → binary in flag.

### B. Đọc `/proc/<pid>/mem` (dự phòng nếu host không có gdb)
- Đọc 33 con trỏ từ bảng JIT; đổi pointer → offset qua PIE base lấy từ `/proc/<pid>/maps`;
  tra vào map 65 comparator (quét `80 7d fc XX` trong file).
- ⚠️ Bảng bị xoay ~1s/lần ⇒ phải **sample nhiều lần và lấy "đường chéo"**:
  ký tự của vị trí `j` là giá trị đọc được ở snapshot lúc `j` đang được kiểm tra
  (≈ `t = j + 0.5s`).

### C. Timing side-channel (đã thấy trong writeup khác)
- Kết nối nhiều lần, đo thời gian phản hồi; vị trí đúng làm chậm hơn (~1.05s vs ~1.15s).
- Tốn nhiều round-trip; chỉ dùng khi A và B bất khả thi.

## Dead-end đã biết (từ writeup công khai)
- ❌ `break comparator_0` / đặt breakpoint theo tên: bảng rỗng trước khi service vá ⇒
  gdb không resolve được ký hiệu. **Phải break tại indirect call site.**
- ❌ Chụp bảng JIT 1 lần lúc program start: đa số entry stale/zero vì service xoay bảng.

## Điểm mấu chốt cần nhớ
- Flag in ra khi nhập đúng password; input **đúng 33 byte** ⇒ phần trong ngoặc là 24 ký tự.
- ⚠️ **Wrapper flag của khu library này là `academy{...}`, KHÔNG phải `picoCTF{...}`**
  (bài MSS_ADVANCE Revenge đã dính đúng bẫy này). 33 byte khớp cả hai kiểu
  (`academy{` 8 + 24 + `}` và `picoCTF{` 8 + 24 + `}`) ⇒ phải đọc output thật mới biết.
- Không dùng flag từ writeup công khai: instance/artifact sinh riêng cho từng user.

## KẾT QUẢ (đã giải)
```
password = flag = academy{pr0cf5_d36ugg3r_50f910fd}      (33 ky tu)
```
- PIE base doc tu `/proc/<pid>/maps` (`bias = start(r-xp) - 0x1000`).
- Doc bang tai `bias+0x4120`, poll 50 Hz, 34 snapshot / 33.7 s (doi 1 Hz).
- Snapshot thu `k` -> slot `perm[k]` -> con tro -> `char = *(u8*)(ptr+12)`.
- Thu ca 33 do lech: chi offset 0 cho ra `academy{...}` hop le, cac rotation khac la rac.
- Xac minh: chay `./ad7e550b '<pw>'` -> in `*` (6 ky tu dau duoc chap nhan truoc khi
  instance bi tat; can relaunch de xac minh du 33/33).

### Cong cu trong workspace
| File | Vai tro |
| :--- | :--- |
| `tools/instance.env` | HOST/PORT/USER/SSHPASS — **cap nhat moi lan relaunch** |
| `tools/solve.sh` | one-shot: ssh -> dump -> phan tich -> in flag |
| `tools/solve_on_host.py` | chay TREN HOST, dump bang JIT (bom qua `ssh 'python3 -'`) |
| `tools/analyze_dump.py` | phan tich local, thu 33 rotation, chon ung vien hop le |
| `tools/rc.sh`, `rc_stdin.sh` | chay lenh tu xa (co/khong cap tty) |
| `tools/rcp.sh`, `scp_up.sh`, `ssh_put.sh` | keo/tha file (tha bi chan do FS read-only) |
| `tools/scan_comparators.py` | quet tinh 65 comparator + tim mang |
| `tools/probe_table*.py` | cac ban tham do bang JIT |

### BAI HOC MOI (khac hoan toan writeup cong khai)
- Host **khong co gdb**, `/` va `/tmp` **READ-ONLY** ⇒ khong cai/copy gi duoc;
  nhung binary tu bat `PR_SET_PTRACER_ANY` ⇒ **doc `/proc/<pid>/mem` khong can gdb**.
- Chong timing: fail o vi tri `i` van in bu `(33-i)` dau `*` + `sleep(1)` moi dau
  ⇒ tong output va tong thoi gian **khong doi** ⇒ brute-force/timing deu vo dung.
- Password KHONG nam trong binary (`.bss` toan 0) ⇒ `strings` vo nghia.

## Cần gì để tiến
1. **SSH của instance** (panel challenge cấp): host, port, username, password.
2. Binary `jitfp` (nếu portal cho tải client-side) → bỏ vào `src/`.
