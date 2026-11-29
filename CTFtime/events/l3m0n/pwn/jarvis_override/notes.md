# 📝 RECON NOTES: jarvis_override (PWN) — L3m0nCTF 2026

## 1. Nguồn bài
- Challenge id `114`, slug `jarvis-override`, tác giả `BabaYaga`, độ khó *hard*, `max_attempts=0` (không giới hạn).
- Không có `connection_info` trong API; instance TCP phải bật thủ công:
  - `POST /api/v1/l3mon/instances` body `{"challenge_id":114}` + header `CSRF-Token` (nonce lấy từ `<meta name="csrf-token">` ở `/board/jarvis-override`).
  - Trả về: `{"state":"running","protocol":"tcp","host":"h1.inst.l3m0nctf.xyz","port":30010,"expires_in":898}` (TTL ~15 phút, tối đa 3 instance/studio, cooldown 60s).
  - Gia hạn: `POST /api/v1/l3mon/instances/114/renew`; dừng: `DELETE /api/v1/l3mon/instances/114`.
- File đính kèm: `/files/a442cef08eb1b08542bbd697abba173b/jarvis` — tải được trực tiếp bằng cookie phiên (URL có `?token=` bị platform cắt cụt nhưng KHÔNG cần token nếu đã đăng nhập).

## 2. Triage binary (đo thật)
```
jarvis: ELF 64-bit LSB pie executable, x86-64, stripped, 18568 B
checksec: Full RELRO | No canary | NX enabled | PIE enabled | libseccomp
alarm(0xf0) = 240s ; seccomp: chặn execve (59) và execveat (322)
```
Chuỗi đáng chú ý:
- `STARK-CORE 2.4.1 ... diag-key=L3m0n{a7c31f0e5b92d4486ff1c07a3e5d9b21}` → **DECOY 1** (nằm trong .rodata).
- `[JARVIS] Core authorisation: L3m0n{5d0b8e14c7a36f92014bd8e3fa7c6520}` → **DECOY 2** (menu 9 "Override Core" chỉ in chuỗi này).
- `[JARVIS] Core override: %s` + `/app/flag.txt` → đường dẫn thật, chỉ chạy khi gọi `FUN_00101e3a` với `*(obj+0x10) == 0x9C4E17B3A5D2680F`.

## 3. Giao thức PoW (bắt buộc trước menu)
`sha256(token_hex_16 || S)` phải bắt đầu bằng **21 bit 0**; `S` 1–32 ký tự in được, không whitespace.
Brute bằng Python ~2^21 hash: ~1–3 giây/lần.

## 4. Layout object trên heap (từ decompile)
```
command (malloc 0x28):
  +0x00 data[0x18]      <- "Issue Command" read(0, buf, 0x18)
  +0x18 integrity key   <- bản copy của DAT_001051f0 (urandom 8B, NUL -> '*')
  +0x20 fn ptr          <- FUN_00101dd6 ("[COMMAND] Executing: %.24s")

protocol (malloc 0x20):
  +0x00 name[0x10]      <- read(0, buf, 0x10)
  +0x10 version (u64)   <- scanf("%lu")
  +0x18 fn ptr          <- FUN_00101da0 ("[PROTOCOL] %s v%lu")

token (malloc 0x20):
  +0x00 code[0x10] ; +0x10 auth (u64, scanf) ; +0x18 fn ptr <- FUN_00101e04
```

## 5. Hai lỗi dùng để khai thác
1. **Leak PIE** — `Show Protocol` dùng `printf("[PROTOCOL] active: %s", ptr)`: nhập version = `18446744073709551615` (0xFF*8, không có byte 0) → `%s` chạy xuyên qua +0x10 sang fn ptr +0x18 và in 6 byte đầu của `FUN_00101da0` (dừng ở 2 byte 0 cao). `base = leak - 0x1da0`.
2. **Leak key** — `Show Command` dùng `%.32s`: 24 byte data + đúng 8 byte key (key luôn khác 0 nên không cắt sớm). Đặt data = `'A'*24`.
3. **Ghi đè** — `Edit Command` kiểm tra `if (len < 0x19)` bằng so sánh **có dấu**, nên `-1` lọt qua; sau đó `read(0, ptr, (uint)len)` = `read(0, ptr, 0xFFFFFFFF)` → heap overflow ngay từ chính chunk command, cho phép ghi đè `+0x10` (magic), `+0x18` (key), `+0x20` (fn ptr).
4. **Gọi hàm ẩn** — `Execute Command` kiểm tra `*(cmd+0x18) == key` rồi `call *(cmd+0x20)`; trỏ fn ptr vào `FUN_00101e3a` (0x1e3a) và đặt magic ở `+0x10` → đọc `/app/flag.txt`.

## 6. Bẫy đã gặp (ghi lại để không lặp)
- **Partial overwrite 2 byte thấp KHÔNG dùng được**: PIE base chỉ align 0x1000, không align 0x10000 → byte thứ 2 của địa chỉ chứa nibble của base. Ghi `\x3a\x1e` làm con trỏ nhảy ra ngoài mapping → SIGSEGV tại `rip = base_wrong+0x1e3a` (đã xác nhận bằng core dump + gdb: `si_addr == rip`, trang không được map).
- Menu 9 "Override Core" và 2 chuỗi `L3m0n{...}` trong .rodata là decoy; nộp chúng sẽ sai (bài này unlimited attempts nhưng vẫn phí thời gian).
- `python3` của tool-venv Hermes **không có pwntools** trong phiên này → phải chạy `/usr/bin/python3 exploit.py`.

## 7. Bằng chứng
- Local: `python3 exploit.py local` (với `/app/flag.txt = TESTFLAG{local_verify_ok}`) → `[JARVIS] Core override: TESTFLAG{local_verify_ok}` → chứng minh chain chạm đúng `FUN_00101e3a`.
- Remote: `h1.inst.l3m0nctf.xyz:30010` → `[JARVIS] Core override: L3m0n{0d0cb10ba863f3ff58c98aa39c835a20}`.
- Nộp: `POST /api/v1/challenges/attempt {"challenge_id":114,...}` → `{"status":"correct","value":320}`; đọc lại `GET /api/v1/challenges/114` → `solved_by_me=true, attempts=1`.
