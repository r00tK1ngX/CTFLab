# Horsetrack — notes tác chiến

## Thông tin instance (CyLab Security Academy)
- Challenge id: **353** | event: picoCTF 2023 (id 72) | category: Binary Exploitation (id 6)
- Instance: `on_demand`, expires ~10 phút → GET `/api/challenges/353/instance/`, nếu không
  `RUNNING` thì PUT lại (hoặc chỉ cần `nc` lại là nó tự dựng).
- Remote: `nc xebec.cylabacademy.net 35825`
- Files (assets sinh theo hash, ổn định):
  `https://challenge-files.cylabacademy.net/library/016acdecf72ee9c5a658660daee2175b42f75d741642a7cbe788ba882decde27/{vuln,libc.so.6,ld-linux-x86-64.so.2}`
- sha256: vuln `92d304e2c3889bd3da483d503ece811e88f0bcf92e84cddbede1b65538e649bc`,
  libc `c6daa3cf81f0366f7dd9f509bca0958818250916ab6c177fc0a2b4d8548cddc4`,
  ld `5bf496c5b37325c4a5d8be139fc091c390adfe818332857b0a55234fb25ec724`

## Protections
`Partial RELRO | canary | NX | No PIE | stripped` — libc **Debian GLIBC 2.33-1** (= safe-linking ON,
`__free_hook` còn nhưng không cần dùng).

## Bản đồ nhanh
- `main`: `p = malloc(0x120)` → 18 slot × 0x10 `{char*name; int pos; int in_use;}`
- menu `1` add / `2` remove / `3` race / `4` exit / **`0` head-start = primitive**
- `read_n()` (0x401226): bỏ qua `'\n'`, **return sớm tại `0xff`**, không ghi NUL.
- Head start: `read_16bytes(*(p+idx*0x10))` **không check `in_use`** → UAF write 16B.
- `remove`: `free(name)` mà **không NULL** con trỏ.

## Địa chỉ dùng trong exploit
| addr | ý nghĩa |
|---|---|
| 0x4040E0 | `stderr@COPY` (biến FILE* được truyền làm tham số) |
| 0x404040 | `setbuf@GOT` |
| 0x404048 | `system@GOT` |
| 0x404050 | `printf@GOT` |
| 0x401096 | `system@plt+6` (push 6; jmp PLT0 → resolve reloc idx 6 = system) |
| 0x401B90 | call-site `setbuf(stderr, 0)` → dùng làm payload cho printf@GOT |

Heap geometry sau 5 lần add đầu: `H | h15=H+0x130 | h16=H+0x150 | h17=H+0x170 | A=H+0x190 | B=H+0x1B0`.

## Kết quả
`academy{t_cache_4ll_th3_w4y_2_th4_b4nk_1ed79fe2}` — submit OK (`correct: true`, solved_by_user: true).

## Dead-end / cảnh báo
- Payload poison **không được chứa `0x0a`** (reader nuốt newline) và **không được chứa `0xff`**
  (reader return sớm) → exploit phải retry với connection mới (ASLR đổi) chứ không hardcode.
- Đừng quên: mỗi lần `race` tốn ~1s do `system("sleep %d")`, và race **chỉ dùng được 1 lần**
  (sau đó cờ `cheated` → "caught cheating" → exit). Mọi thao tác poison phải xong trước/sau race đúng thứ tự.
