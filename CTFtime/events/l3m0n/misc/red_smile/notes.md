# RED SMILE — notes (l3m0nCTF / Misc / id 134 / BabaYaga / medium)

## Triage
- Board: https://play.l3m0nctf.xyz/board/red_smile — dynamic 500→50, 53 solves lúc bắt đầu, max_attempts=0.
- Attachment: `evidence_log.zip` (292 590 B) = `case_file.txt` (2 368 B) + `evidence_log.txt` (2 050 B) + `exhibit_14.jpg` (291 450 B).
- `file exhibit_14.jpg` → `data` ⇒ header JPEG bị phá. Hexdump: `00 00 00 00 00 10 4a 46 49 46` = `FF D8 FF E0` (SOI + APP0 marker) bị ghi đè bằng 0.

## Dữ kiện narrative (đều là clue thật, không phải màu)
| Nguồn | Dữ kiện | Ý nghĩa kỹ thuật |
| :--- | :--- | :--- |
| evidence_log.txt | `SHA-256 at intake: 17a802b1…8127b4` | oracle byte-exact cho bản vá |
| evidence_log.txt | `2014-08-02 22:51 Opened by J. KELLER, Records. Reason: (none entered)` | nghi phạm nội bộ / nguồn decoy |
| evidence_log.txt | `2019-03-11 Post-migration check: FAILED. Viewer cannot open item.` | hỏng trong lần migrate ARCHIVE/NG |
| case_file.txt | EX-15 index card "never reached the lab", chỉ còn trong EX-14 | nội dung card nằm trong ảnh |
| case_file.txt | MAGPIE, Starlite room "12", Curtis Dray | red herring điều tra, không dùng cho flag |

## Rã marker (bản gốc nhận được)
```
0000: 00 00 00 00 | 00 10 'JFIF'      <- mất FF D8 FF E0
01CA: 00 00 00 00 | 08 03 C0 05 A0 …  <- mất FF C0 00 11 (SOF0, Lf = 8 + 3*3 = 17)
```
Hai vùng *đúng 4 byte* bị zero. Không byte nào khác bị đụng ⇒ sửa marker là đủ, không cần re-encode.

## Vá
```python
d[0x000:0x004] = b'\xff\xd8\xff\xe0'   # SOI + APP0
d[0x1CA:0x1CE] = b'\xff\xc0\x00\x11'   # SOF0, length = 8 + 3 components*3 = 17
```
- `sha256(repaired) = 17a802b1edb68c817cb0f79e6d58054fb205512b015ecde272086f2e538127b4` **== intake hash** ⇒ bản vá byte-exact, ảnh là bản gốc 2006 thật.
- `sha256(delivered) = ea91618a…25ee31` (khác) ⇒ file trong zip đúng là bản đã bị zero hoá 2 chỗ.
- Decode OK: 1440×960 RGB, chuỗi marker lành: `E0(16) E1(226) FE(70) DB(67) DB(67) C0(17) C4(30) C4(106) C4(28) C4(68) DA(12)`.

## Hai ứng viên — chọn cái nào
| Nguồn | Chuỗi | Phán quyết |
| :--- | :--- | :--- |
| COM (0xF8, len 70) | `for the agent who finally opens this. L3m0n{sm1l3_f0r_th3_c4m3r4} :)` | **DECOY**. Đọc được chỉ bằng `file`/`strings` ngay sau khi vá 4 byte đầu; giọng "thân thiện" mâu thuẫn với custody log ("nobody has looked at it in years") ⇒ do J. KELLER đặt |
| Seal trong pixel | `L3m0n{34ed8ffb576461f4758511b909556c9c}` | **FLAG THẬT**. Phải decode đủ ảnh mới thấy; đúng câu "Get it open, find the flag" |

Đối chứng mật độ giải: 53 solves / medium ⇒ đường đi ngắn: vá header rồi *mở ảnh*, không phải grep metadata.
Decoy là bẫy kinh điển: chuỗi flag nằm trong metadata (rẻ, hiện ra trước) còn flag thật nằm trong pixel (cần decode).

## Nộp
`POST /api/v1/challenges/attempt {"challenge_id":134,"submission":"L3m0n{34ed8ffb576461f4758511b909556c9c}"}`
→ `status: correct`, value 411, 68 solves lúc nộp. Read-back: `solved_by_me=true, attempts=1`.

## Trả lời phần "deduce the suspect"
- Index card (tent 2) trong ảnh: `ASK FOR "LANTERN MOTH"` ⇒ cách liên lạc với nguồn tin / kẻ vẽ mặt cười.
- Nội bộ rò rỉ: J. KELLER (Records, mở hồ sơ 2014 không lý do) — lớp narrative, không phải input cho flag.

## Dead-end đã loại (đừng đi lại)
- `exiftool`/`strings` chỉ ra COM comment ⇒ nộp ngay = sai (decoy).
- Không có payload LSB/append sau EOI (`FF D9` đúng là 4 byte cuối, 0 byte thừa) ⇒ không cần binwalk/zsteg cho flag này.
- Vá 2 byte `FF C0` mà quên length (`00 08` thay vì `00 11`) ⇒ PIL/`identify` vẫn đọc ra 1440×960 nhưng `load()` báo `broken data stream`, và hash KHÔNG khớp intake. Length SOF0 = 8 + 3·Nf = 17.
