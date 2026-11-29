# THE TIP LINE — notes (l3m0nCTF / Misc / id 136 / BabaYaga / medium)

## Triage
- Board: https://play.l3m0nctf.xyz/board/the_tip_line — dynamic 500→50, 43 solves lúc bắt đầu, max_attempts=0.
- Attachment: `tip_line_06-1147.zip` = `tip_line_06-1147.sealed` (6 124 B) + `unseal.py` (7 335 B, tool chính thức của "CBI Records").
- Tiền đề nối EP1: tên trên index card EX-14 = `LANTERN MOTH`; "evidence seal" của exhibit = flag EP1.

## Bước 1 — mở sealed file (scrypt)
Header `CBI-RECORDS-SEALED/1` + JSON:
`kdf=scrypt, n=131072, r=8, p=1, salt=96f7fc078d2f75d149cc83ee3f88520c, mac=hmac-sha256, stream=shake256`
Passphrase = `normalize_seal(seal) + "\n" + normalize_name(name)`:
- seal: strip whitespace, bỏ wrapper `L3m0n{}`, lowercase → `34ed8ffb576461f4758511b909556c9c`
- name: strip quote/space đầu-cuối, UPPERCASE, gộp whitespace → `LANTERN MOTH`

```bash
python3 unseal.py tip_line_06-1147.sealed \
  --seal 'L3m0n{34ed8ffb576461f4758511b909556c9c}' --name 'LANTERN MOTH' --out released
```
→ `call_log.csv` (33 dòng) + `transcripts.txt`.

Lưu ý: dán nguyên card `ASK FOR "LANTERN MOTH"` vào `--name` thì **bị từ chối** (release refused) — normalize_name chỉ bỏ ngoặc ở hai ĐẦU chuỗi, nên phải dùng đúng cái tên.

## Bước 2 — đọc transcripts
- `TL-1131` (12/11, 30 dòng × 50 chữ = 1 495 chữ): 5 chữ/nhóm, đọc cho operator chép.
- `TL-1164A` (21/11, 7 dòng = 340 chữ): "nhóm mới", thay nhóm cũ.
- Chi tiết vàng trong TL-1131: `[23:26 The line dropped ... he said "from the last one" and read the group before again. Written down as he read it.]` ⇒ dòng 22 kết thúc `...FHMQY`, dòng 23 mở đầu `FHMQY` ⇒ **có 1 nhóm 5 chữ bị chép lặp, phải bỏ** thì khoá mới thẳng cột.

## Bước 3 — Vigenère
- `IC` toàn chuỗi TL-1131 = 0.0402 (đa bảng chữ), quét IC theo cột: đỉnh tại k = 9/18/27/36 (bội của 9) ⇒ **chu kỳ khoá = 9**.
- Giải từng cột bằng chi-square với tần suất tiếng Anh ⇒ khoá `JUOFWYRXT`, plaintext mở ra tiếng Anh trôi chảy 1 490 chữ ⇒ xác nhận.
- TL-1164A: cùng họ Vigenère nhưng khoá = chính tên nguồn tin `LANTERNMOTH` (11) ⇒ plaintext sạch.

## Bước 4 — plaintext quyết định (TL-1131, bản THẬT)
> FOR THE AGENT ON THE MARSH CASE AND NOBODY ELSE ... I WILL NOT CALL THIS LINE AGAIN AND **IF ANYONE CALLS AFTER TONIGHT USING MY NAME IT IS NOT ME** ... DO NOT TRUST THE BIRD, YOUR AGENT PAYS, HE SELLS TO BOTH SIDES ... IF THE BUREAU NEEDS TO REACH ME PUT A NOTICE IN THE PERSONAL COLUMN OF THE LODI PAPER AND QUOTE THE REFERENCE I GIVE AT THE END AND NOTHING ELSE ... ASK FOR THE BOX HELD BY **CLARA HOLLOWAY** ... THE REFERENCE. REFERENCE BEGINS `FOUR FOUR FOUR BRAVO FOXTROT FIVE SEVEN DELTA TWO ALPHA TWO ALPHA ZERO BRAVO FOUR SEVEN THREE SEVEN FOUR TWO SIX DELTA EIGHT ONE FOUR FOUR SEVEN DELTA DELTA SEVEN SEVEN CHARLIE` REFERENCE ENDS. I AM SORRY ABOUT EVELYN ...

NATO → `444BF57D2A2A0B4737426D81447DD77C` (32 hex) ⇒ flag `L3m0n{444bf57d2a2a0b4737426d81447dd77c}`.

## Hai decoy (cùng một bàn tay: J. KELLER, 2014)
| Nguồn | Nội dung | Vì sao là giả |
| :--- | :--- | :--- |
| `call_log.csv` dòng `TL-1164A` | register chứa `L3m0n{m0th_t0_th3_fl4m3}` | `entered_by=jkeller`, `entered_at=2014-08-02 23:07` — đúng kẻ đã mở exhibit EX-14 trái phép 2014 ở EP1 |
| toàn bộ `TL-1164A` (transcript) | "DISREGARD THE GROUPS I GAVE YOU ON THE TWELFTH ... THE MAN YOU WANT IS CURTIS DRAY ... QUOTE THE REFERENCE I GAVE YOUR DESK" | nguồn tin trong TL-1131 đã tuyên bố **ai gọi sau đêm đó bằng tên ông ta thì KHÔNG phải ông ta**; dòng log này do jkeller nhập 2014 ⇒ kẻ mạo danh, đẩy sang Curtis Dray (ex-boyfriend; EP1 đã nói "not your man") |

Vì vậy: reference thật = bản NATO trong TL-1131; tên phải hỏi cho episode sau = `CLARA HOLLOWAY` (không phải `CURTIS DRAY`).

## Nộp
`POST /api/v1/challenges/attempt {"challenge_id":136,"submission":"L3m0n{444bf57d2a2a0b4737426d81447dd77c}"}`
→ `status: correct`, value 450, 51 solves. Read-back: `solved_by_me=true, attempts=1`, place 89th, score 2827.

## Dead-end đã loại
- `--name 'ASK FOR "LANTERN MOTH"'` ⇒ release refused (scrypt ra khoá khác).
- Thử seal khác (`EX-14`, `06-1147`, decoy `L3m0n{sm1l3_...}`) ⇒ refused; seal đúng là flag EP1.
- Đừng quên bỏ nhóm `FHMQY` lặp: nếu không, plaintext đúng ~600 chữ đầu rồi thành rác (khoá 9 lệch 5 mod 9).
- `IC` theo cột ở k=18 cũng cao bằng k=9 (18 = 2×9) ⇒ khoá in ra `JUOFWYRXTJUOFWYRXT`; cùng một khoá, không phải lỗi.
