# 📝 RECON NOTES — the_vantage_signal (CRYPTO, id 41, CJ7) — SOLVED

- **Target URL / Host:** https://play.l3m0nctf.xyz/board/the_vantage_signal
- **Challenge ID:** 41 · **Value:** 372 TRP (solves: 81) · **Status:** `CORRECT`
- **Flag:** `L3m0n{544a32937e725883092952efe86ba8b9}`

## 1. Nguyên nhân bị tắc ở các pass trước (Root Cause Analysis)
1. **Nhầm key Voice 2**: `LNEFU` dùng key `"orbit"` (gợi ý trực tiếp tại dòng 19: *"as though it were orbit a key rather than using one"*), giải ra `76d7b` — **không phải** `7` (`oqhix`) hay `void` (`096c9`).
2. **Bỏ sót lớp Caesar `+4` / `-4` toàn cục trên chuỗi 32 ký tự**:
   - Toàn bộ 27 ký tự của Voice 1, 3, 4, 5, 6 (`988e`, `ib69cc74d`, `6d9`, `6ijica`, `fecfd`) và 5 ký tự của Voice 2 (`76d7b`) đều thiếu `0, 1, 2, 3` và chỉ nằm trong tập 16 ký tự `{4..9, a..j}`.
   - Đây chính là ảnh của hệ hex `0-9a-f` qua phép dịch `+4 mod 36` trên `a-z0-9`!
   - Vì `988e`, `6d9`, `fecfd` vô tình toàn ký tự hex, các lần thử trước tưởng nhầm chúng đã là plaintext cuối cùng và chỉ sửa `v3`/`v5` — dẫn đến sai toàn bộ.
   - `ASSEMBLY NOTE` yêu cầu ghép liền 6 phần trước khi xử lý tiếp, và `THE FINAL VOICE` (*"read it again, from the top, and count only what stands at the front of the room"*) cho acrostic 4 đoạn (`V`antage, `O`fficers, `I`nstruments, `D`eep) = `VOID`, **count = 4** → dịch ngược `-4 mod 36` trên cả 32 ký tự.

## 2. Bảng giải mã 7 lớp
| Voice | Ciphertext | Thuật toán | Kết quả trung gian | Sau Caesar `-4` |
|---|---|---|---|---|
| 1 | `66 88 65 99 77 65 15` | Polybius 6×6 (bỏ `77,88,99`) | `988e` | `544a` |
| 2 | `LNEFU` | Vigenère mod 36 (`key="orbit"`) | `76d7b` | `32937` |
| 3 | `18DA77CF6` | Atbash mod 36 | `ib69cc74d` | `e72588309` |
| 4 | `1c4e13` | XOR `0x2A` | `6d9` | `295` |
| 5 | `HBR6OIGIF1CJFNOIB9MC0O2A` | Mỗi ký tự thứ 4 (1-based `4,8..24`) | `6ijica` | `2efe86` |
| 6 | `72S7X` | Affine nghịch `(a=5, b=8)` mod 36 | `fecfd` | `ba8b9` |
| 7 | Narrative acrostic | `V-O-I-D` (4 đoạn) → count = 4 | `VOID` (`4`) | dịch `-4 mod 36` |

- Chuỗi ghép (32 ký tự): `988e76d7bib69cc74d6d96ijicafecfd`
- Sau `-4 mod 36` (32 hex): `544a32937e725883092952efe86ba8b9`
- Flag: `L3m0n{544a32937e725883092952efe86ba8b9}`
