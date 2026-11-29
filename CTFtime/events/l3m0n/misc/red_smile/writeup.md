---
title: "RED SMILE — JPEG header zeroed, flag nằm trong pixel (không phải COM metadata)"
ctf_event: "l3m0n"
category: "misc"
difficulty: "medium"
points: 411
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{34ed8ffb576461f4758511b909556c9c}"
tags: [misc, forensics, jpeg, file-repair, decoy-flag]
---

# 🚩 [WRITEUP] RED SMILE (MISC) — THE MENTALIST EP.1

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

Ảnh vật chứng `exhibit_14.jpg` bị phá header: **đúng hai vùng 4 byte bị ghi đè bằng `00`** — `FF D8 FF E0` (SOI + APP0 marker) ở offset 0 và `FF C0 00 11` (SOF0 + độ dài segment) ở offset `0x1CA` — nên mọi viewer từ chối mở. Vá lại hai marker đó là ảnh decode được ngay, **và bản vá được chứng minh byte-exact vì `sha256` khớp đúng mã băm tiếp nhận 2006 ghi trong custody log**.

Sau khi mở ảnh, có **hai chuỗi dạng flag**: một trong COM metadata (decoy, đọc được ngay bằng `file`/`strings`) và một khắc trên seal CBI nằm trong chính pixel của ảnh — **cái sau mới là flag thật**.

- **Mục tiêu**: lấy flag giấu trong vật chứng EX-14.
- **Điểm gãy chính**: corruption có chủ đích ở tầng marker JPEG (không phải entropy data), 8 byte tổng cộng.

---

## 02. TRINH SÁT & MỔ XẺ VẬT CHỨNG (RECON & ROOT CAUSE ANALYSIS)

### A. Triage ban đầu

```bash
unzip -o evidence_log.zip      # case_file.txt, evidence_log.txt, exhibit_14.jpg
file exhibit_14.jpg            # -> "data"   (không nhận ra JPEG)
xxd -l 32 exhibit_14.jpg
# 00000000: 0000 0000 0010 4a46 4946 0001 0100 0001
#                 ^^^^ mất FF D8 FF E0, còn lại length 0x0010 + "JFIF"
```

Chữ ký JPEG chuẩn phải là `FF D8 FF E0 00 10 4A 46 49 46`. Ở đây 4 byte đầu thành `00 00 00 00` ⇒ **SOI (`FFD8`) và APP0 marker (`FFE0`) bị zero hoá**, còn trường length `00 10` và chuỗi `JFIF` vẫn nguyên. Vậy corruption là "xoá marker", không phải "cắt cụt header".

### B. Mổ xẻ cấu trúc segment

Parse tuần tự marker sau khi vá tạm 4 byte đầu thì lộ điểm gãy thứ hai:

```text
0x0000: 00 00 00 00 | 00 10 'JFIF'         <- (1) mất FF D8 FF E0
0x01CA: 00 00 00 00 | 08 03 C0 05 A0 03 …  <- (2) mất FF C0 00 11 (SOF0)
0x02DB: entropy data … 0x47282: FF D9
```

SOF0 hợp lệ phải là:

```text
FF C0 | 00 11 | 08 | 03 C0 | 05 A0 | 03 | 01 22 00 | 02 11 01 | 03 11 01
marker  Lf=17  prec  h=960   w=1440  Nf  comp1     comp2      comp3
```

`Lf = 8 + 3·Nf = 8 + 9 = 17 = 0x0011`, đúng bằng số byte thực tế còn lại trong segment ⇒ **chỉ đúng 4 byte `FF C0 00 11` bị ghi 0**, không mất dữ liệu nào khác (DQT `0x140`, DHT `0x1DD/0x1FD/0x269/0x287`, SOS `0x2CD`, entropy data, `FFD9` — tất cả nguyên vẹn).

- **Cơ chế lỗi**: JPEG decoder đồng bộ marker bằng cách quét byte `FF`, nên một marker bị zero là toàn bộ luồng parse lệch ngay từ byte 0; `SOI` sai ⇒ mọi tool trả "data"/"cannot identify". Đây là corruption *cấu trúc*, không phải corruption dữ liệu nén.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**: dạy đọc **cấu trúc container** (JPEG segment/marker) thay vì tin vào công cụ. Không cần kiến thức nén ảnh, chỉ cần biết `FFD8`/`FFE0`/`FFC0` là gì và `Lf` được tính ra sao.
- 🧾 **Custody log chính là oracle**: dòng `SHA-256 at intake: 17a802b1…8127b4` biến bài "đoán mò header" thành bài **kiểm chứng được** — vá đúng thì hash khớp tuyệt đối; vá sai (ví dụ để `00 08`) thì ảnh vẫn hiện 1440×960 nhưng `load()` báo `broken data stream` và hash lệch. Đây là thiết kế rất tốt: có đáp án tự kiểm tra ngay trong đề.
- 🕳️ **Bẫy chính (decoy flag)**: segment `COM` (marker `0xFE`, offset `0xF8`, len 70) chứa:

  ```text
  for the agent who finally opens this. L3m0n{sm1l3_f0r_th3_c4m3r4} :)
  ```

  Chuỗi này hiện ra **ngay** khi vá 4 byte đầu, thậm chí `file`/`exiftool` in luôn ra — rẻ nhất và dụ nhất. Nhưng nó **mâu thuẫn với chính custody log** ("nobody has looked at it in years") và mang giọng điệu của kẻ đã mở hồ sơ trái phép: `2014-08-02 22:51 Opened by J. KELLER, Records. Reason: (none entered)`. Flag thật nằm trong **pixel** — phải decode đủ ảnh mới thấy, đúng câu đề bài "Get it open, find the flag".
- 🕳️ **Rabbit holes phụ**: MAGPIE trị giá $500, matchbook "Starlite room 12", cựu người yêu Curtis Dray, tuần tra viên nghỉ hưu Voss — toàn bộ là narrative điều tra ("deduce the suspect"), không byte nào ảnh hưởng flag.
- ⚡ **Intended vs Unintended**: intended = vá header + đọc seal. Không có đường tắt thật: COM decoy là đường tắt *giả*; không có payload sau EOI, không có LSB.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT

1. **Carve**: unzip `evidence_log.zip` → 3 file; nhận ra `exhibit_14.jpg` là JPEG bị xoá chữ ký.
2. **Xác định chính xác byte bị phá**: so sánh với chữ ký chuẩn ⇒ mất `FF D8 FF E0`; parse marker ⇒ mất `FF C0 00 11`.
3. **Vá tối thiểu** (8 byte, không re-encode, không "header transplant" mù):
   ```python
   d[0x000:0x004] = b'\xff\xd8\xff\xe0'   # SOI + APP0
   d[0x1CA:0x1CE] = b'\xff\xc0\x00\x11'   # SOF0 + Lf = 8 + 3*3
   ```
4. **Chứng minh bản vá**: `sha256(repaired) == 17a802b1edb68c817cb0f79e6d58054fb205512b015ecde272086f2e538127b4` — trùng đúng hash tiếp nhận ⇒ **byte-exact, không thêm bớt gì của "nghi phạm"**.
5. **Decode & đọc**: PIL mở 1440×960 RGB; crop vùng seal `y≈845..905` phóng 3× ⇒ đọc flag.
6. **Phân xử decoy**: COM chứa flag khác ⇒ loại vì (a) đọc được ở mức metadata, (b) mâu thuẫn custody log, (c) đề yêu cầu "get it open, find the flag" (trong ảnh).
7. **Nộp & read-back**: `status: correct`, value 411, `solved_by_me: true`, `attempts: 1`.

### 💻 PoC hoàn chỉnh (`./solve.py`)

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/misc/red_smile && /usr/bin/python3 solve.py
```
```text
[*] exhibit_14.jpg : 291450 byte, sha256(delivered) = ea91618a…25ee31
[*] intake sha256  : 17a802b1…8127b4  (khác => hồ sơ đã bị sửa sau khi tiếp nhận)
[+] repaired       : sha256 = 17a802b1edb68c817cb0f79e6d58054fb205512b015ecde272086f2e538127b4
[+] PROOF          : sha256(repaired) == intake sha256  -> vá byte-exact
[+] markers        : 0x2:E0(16), 0x14:E1(226), 0xf8:FE(70), 0x140:DB(67), 0x185:DB(67),
                     0x1ca:C0(17), 0x1dd:C4(30), 0x1fd:C4(106), 0x269:C4(28), 0x287:C4(68), 0x2cd:DA(12)
[+] decoded        : 1440x960 RGB
[!] COM (DECOY)    : for the agent who finally opens this. L3m0n{sm1l3_f0r_th3_c4m3r4} :)
[FLAG] L3m0n{34ed8ffb576461f4758511b909556c9c}
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{34ed8ffb576461f4758511b909556c9c}
```

Nguồn: seal "CBI FORENSIC IMAGING UNIT / CASE 06-1147 EX-14 11/05/2006 / EVIDENCE SEAL" khắc trong pixel ảnh (vùng `y≈865..900` của `src/scene.png`).

Phụ chú (không nộp): index card của tent 2 trong ảnh ghi `ASK FOR "LANTERN MOTH"` — manh mối "deduce the suspect"; kẻ mở hồ sơ trái phép là **J. KELLER**, Records (2014-08-02 22:51, không lý do), tác giả của COM decoy.

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA

- 🧠 **Marker JPEG**: `FFD8` SOI, `FFE0` APP0, `FFC0` SOF0, `FFC4` DHT, `FFDB` DQT, `FFDA` SOS, `FFFE` COM; `Lf(SOF0) = 8 + 3·Nf`. Một marker bị xoá ⇒ mọi viewer báo "data"/"cannot identify" dù dữ liệu nén còn nguyên.
- 🛠️ **Mẫu script chuẩn để tái dùng**: repair *tối thiểu* (chỉ đụng byte hỏng) → parse lại toàn bộ marker để chứng minh không desync → decode → so `sha256` với hash tham chiếu nếu đề có cung cấp. Không bao giờ "re-encode" hay lấy header từ ảnh khác khi có oracle hash.
- ⚠️ **Sai lầm/lãng phí**: lần vá đầu chỉ sửa `FF C0` mà quên length (`00 08`), `identify` vẫn in 1440×960 nên tưởng xong, nhưng `load()` báo `broken data stream` và hash lệch — chính hash đã cứu. Bài học: **size đọc được ≠ ảnh decode được**.
- ⚠️ **Bẫy flag trong metadata**: chuỗi `L3m0n{...}` xuất hiện trong COM/EXIF là decoy mặc định. Kiểm tra chéo với narrative (custody log nói "nobody has looked at it") trước khi nộp; đề nói "get it open" nghĩa là nội dung trong ảnh.
- 💡 **Đề tự cho oracle**: ngay khi thấy hash/checksum trong tài liệu đi kèm, dùng nó để khoá đáp án trước khi decode — đây là cách biến bài "đoán" thành bài "chứng minh".

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá lỗi triệt để**: lưu vật chứng số dưới dạng **content-addressed** (hash làm tên/khóa) + bản sao chỉ-đọc (WORM) + verify hash ở mọi lần đọc. Ở đây custody log đã có hash đúng — nếu pipeline migrate so hash trước/sau thì corruption 2019 đã bị phát hiện và tự phục hồi từ bản gốc, thay vì để "FAILED" nằm im 7 năm.
- 🔒 **Defense-in-Depth**:
  1. Kiểm tra **magic bytes ở ranh giới hệ thống** (upload/migrate) — `file`/libmagic bắt được ngay lỗi này.
  2. Lưu kèm **checksum theo từng object** + job verify định kỳ (bit-rot detection); cảnh báo khi lệch.
  3. Renderer/viewer phải **fail closed và log rõ** ("JPEG signature invalid at offset 0") thay vì chỉ "cannot open".
  4. Với ảnh pháp chứng: **giữ nguyên byte gốc**, chỉ đọc bằng công cụ read-only; mọi thao tác sửa phải xuất bản sao có ghi audit (ai, khi nào, lý do) — chính lỗ hổng này (mở hồ sơ 2014 "Reason: (none entered)") là bài học audit trail.
