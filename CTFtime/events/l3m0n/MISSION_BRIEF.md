# 🎯 MISSION BRIEFING: l3m0n

- **Platform / CTFd URL:** https://play.l3m0nctf.xyz/
- **Syndicate Team:** `DTU_CTF` | **Operator:** `r00tK1ngX`
- **Started At:** 2026-11-28 18:27:11
- **Flag Format:** `L3m0n{...}`

## 📊 Scoreboard & Progress
- Current Points: 4113 (API /api/v1/users/me, 2026-11-28 ~23:23 sau khi giải SOUR SEARCH; place 88th)
- Solved Challenges: 14 trong vault này (team: xem API)

## 🚩 Flag Vault (Encapsulated Challenge Summary)
| Challenge | Category | Points | Flag Path | Solved At |
| :--- | :--- | :--- | :--- | :--- |
| LARP | forensics | pending | forensics/LARP/flag.txt | In Progress |
| emulaSON | reverse | 379 | reverse/emulaSON/flag.txt | 2026-11-28 19:36 (local) — đã nộp, solved_by_me=true |
| almost_random | crypto | 288 | crypto/almost_random/flag.txt | 2026-11-28 19:47 (nộp OK) |
| passgen_epoch | crypto | 320 | crypto/passgen_epoch/flag.txt | 2026-11-28 19:55 (nộp OK) |
| vantage_chain_of_locks | crypto | 296 | crypto/vantage_chain_of_locks/flag.txt | 2026-11-28 20:05 (nộp OK) |
| oracles_lattice_v2 | crypto | 331 | crypto/oracles_lattice_v2/flag.txt | 2026-11-28 20:14 (nộp OK) |
| the_vantage_signal | crypto | 372 | crypto/the_vantage_signal/flag.txt | 2026-11-28 21:08 (nộp OK, solved=true) |
| lemon_grove_leak | forensics | 391 | forensics/lemon_grove_leak/flag.txt | 2026-11-28 20:24 (nộp OK) |
| abyssal_vault | forensics | pending | forensics/abyssal_vault/ (chưa có flag) | BLOCKED 2026-11-28: đã loại trừ toàn bộ họ LSB/encoding/tool, cần hint |
| the_unseen_layer | forensics | pending | forensics/the_unseen_layer/ (chưa có flag) | BLOCKED 2026-11-28: RGBA 667x667, alpha ~hằng, 0 hit mọi họ LSB/interleave/tool |
| metronome | reverse | 227 | reverse/metronome/flag.txt | 2026-11-28 20:40 (nộp OK, flag HOA L3M0N) |
| pressure_cooker | misc | 267 | misc/pressure_cooker/flag.txt | 2026-11-28 20:57 (nộp OK) |
| jarvis_override | pwn | 320 | pwn/jarvis_override/flag.txt | 2026-11-28 21:24 (nộp OK, solved_by_me=true, attempts=1) |
| open_the_eyeeee | crypto | 263 | crypto/open_the_eyeeee/flag.txt | IN PROGRESS — đã trích xuất 156 giá trị 5-bit, xác định là substitution+transposition; xem notes.md |
| TIMMY ON WHEELS | reverse | 479 | reverse/timmy_on_wheels/flag.txt | 2026-11-28 22:24 (nộp OK, solved_by_me=true) — Unity 6.5 IL2CPP metadata v107 (build Cpp2IL dev); flag = SpringMath.Settle(F2, A=300, B=2500, Salt=10000); 2 nhánh khác là decoy chống-cheat |
| THE TIP LINE | misc | 444 | misc/the_tip_line/flag.txt | 2026-11-28 21:47 (nộp OK, solved_by_me=true, attempts=1) — scrypt seal=flag EP1 + name LANTERN MOTH; Vigenere k=9 (bo nhom lap FHMQY); register L3m0n{m0th_t0_th3_fl4m3} = DECOY cua jkeller 2014; name cho EP3 = CLARA HOLLOWAY |
| VISUALIZE | misc | pending | misc/visualize/ (chưa có flag) | BLOCKED 2026-11-29: đã mở PS-2026-1182.sealed (EP3 ref + MIRIAM TESSARO); decoy trắng L3m0n{s33_wh4t_y0u_w4nt_t0_s33}; grid 1499 số homophone base26 chưa giải → thiếu 'word at the door' để mở referral.sealed |
| CHAIN OF CUSTODY | misc | 193 | misc/chain_of_custody/flag.txt | solved_by_me=true (giải lại 2026-11-29): NB2_P04.TIF đổi 2014-08-02 23:22:26 local, MIRIAM TESSARO |
| RED SMILE | misc | 411 | misc/red_smile/flag.txt | 2026-11-28 21:34 (nộp OK, solved_by_me=true, attempts=1) — vá JPEG header (8 byte zero), sha256(repaired)==intake hash; COM flag là DECOY |
| KILL CHAIN | misc | 421 | misc/kill_chain/flag.txt | 2026-11-28 23:09 (nộp OK, solved_by_me=true, attempts=1) — pcap 4 tầng: DNS base32 -> FRAG1+STEGKEY, steghide -> FRAG2, ZIP sau EOI JPEG -> agent -> FRAG3, checkpoint /assemble -> flag |
| SOUR SEARCH | web | 289 | web/sour_search/flag.txt | 2026-11-28 23:22 (nộp OK, solved_by_me=true, attempts=1) — black-box `?q=` nối thẳng vào SQLite `LIKE '%..%'`; error echo + `%` wildcard -> UNION 4 cột -> `sqlite_master` -> `secret_vault.value` (hex) |

## 📝 Operator Notes
- Sử dụng `./chall-init.sh <category> <tên_bài>` để khởi tạo bài thi mới.
- Mỗi bài thi được đóng gói riêng biệt với `flag.txt`, `writeup.md`, `solve.py`, `notes.md`.
