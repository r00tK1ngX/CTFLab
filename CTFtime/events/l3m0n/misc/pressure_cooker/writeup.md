---
title: "PRESSURE COOKER"
ctf_event: "L3m0nCTF 2026"
category: "misc"
difficulty: "Easy"
points: 267
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{53bdc987084ccf0ec7747fc9edee1b12}"
tags: [misc, forensics, zip, nested-archives, recursion, zip-bomb-safety]
---

# 🚩 [WRITEUP] PRESSURE COOKER (MISC)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> `pressure-cooker.zip` chứa **100 tầng zip lồng nhau**, mỗi tầng có **25 entry** (24 file
> telemetry/log/cache giả + đúng **1 zip** dẫn sang tầng sau), kích thước giảm dần
> 1.05 MB → 11.8 KB. Tầng cuối (depth 99) xuất hiện thêm `final/flag.txt`.
> Giải pháp an toàn: **duyệt trong RAM**, chỉ recurse vào entry zip duy nhất, giới hạn depth,
> phát hiện cycle, và quét signature flag trên mọi entry.

- **Mục tiêu**: đi hết chain 100 tầng, lấy artifact cuối.
- **Thử thách chính**: quy mô (100 × 25 file) + mồi nhử + rủi ro giải nén bừa.
- **Kết quả**: `L3m0n{53bdc987084ccf0ec7747fc9edee1b12}` (267 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage tĩnh — chưa giải nén

```bash
unzip -l pressure-cooker.zip
#   pressure-cooker/pressure.zip   1,050,380
#   pressure-cooker/chall.md           1,802
zipinfo -t pressure-cooker.zip
# 2 files, 1,052,182 bytes uncompressed -> quy mo nho, chua phai bomb
unzip -z pressure-cooker.zip          # doc ZIP comment truoc khi lam bat cu dieu gi
```

### B. Tầng 1 — cấu trúc lặp lại

```python
z = zipfile.ZipFile('pressure.zip')
z.comment                      # b'X-Pressure-Chain: active'   <-- hint
[(i.filename, i.file_size) for i in z.infolist()]
# 25 entry: backups/, cache/, diagnostics/, exports/, logs/, misc/, reports/, telemetry/
#   - 24 file 49 B .. 3.4 KB (decoy: log gia, csv cam bien, json "stage_001")
#   - 1 file .zip: backups/trace_dump_8637.zip (1,039,599 B)  <-- stage ke tiep
```

Nội dung decoy rất "thật": `Pipeline Stage 001 Execution Summary`, `sensor_id=SENS_545`,
`node_id=node_08`, `schema_version=2.4.1`… → mục đích là làm người chơi đọc từng file.

### C. Chain 100 tầng (số đo thật)

Mỗi tầng giữ 25 entry nhưng **đổi tên folder + tên zip**, và size giảm ~10.7 KB/tầng:

| depth | archive | size |
|---|---|---|
| 0 | `backups/trace_dump_8637.zip` | 1,050,380 |
| 1 | `reports/telemetry_batch_20bd.zip` | 1,039,599 |
| 10 | `diagnostics/cache_export_9689.zip` | 943,907 |
| 50 | `reports/container_sync_b2a9.zip` | 520,994 |
| 90 | `backups/backup_fragment_de14.zip` | 104,087 |
| 98 | `exports/container_sync_0fbf.zip` | 21,865 |
| 99 | — (không còn zip) | 11,844 |

Tầng cuối có thêm `final/flag.txt`; `misc/notes.txt` = "partition 100",
`diagnostics/diagnostic.txt` = "stage 100" ⇒ khớp 100 tầng.

### D. Walker an toàn (điểm cốt lõi của bài)

```python
data = outer.read('pressure-cooker/pressure.zip')
seen = set()
for depth in range(400):
    h = sha256(data).hexdigest()
    if h in seen: break                      # cycle guard (chong "expansion loops")
    seen.add(h)
    z = zipfile.ZipFile(io.BytesIO(data))    # CHI trong RAM, khong ghi dia
    nested = [n for n in z.namelist() if n.endswith('.zip')]   # thuong dung 1
    for n in z.namelist():                   # quet flag tren MOI entry moi tang
        if n.endswith('.zip'): continue
        if re.search(rb'L3[Mm]0[Nn]\{', z.read(n)): ...
    if not nested: break
    data = z.read(nested[0])
```

**Không** dùng `unzip -r`/`7z x`: 100 tầng × 25 file ≈ hàng trăm MB + hàng nghìn inode, và
không có cách nào kiểm soát nếu archive có entry phình bất thường.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Dạy **"pipeline/multi-stage" thinking**: mỗi tầng "hand off state" bằng đúng 1 artifact;
    người chơi phải tìm ra *quy luật* (1 zip/tầng, size giảm dần) thay vì đọc 25 file.
  - Dạy **an toàn khi mở archive lạ**: brief cảnh báo rõ "do not unpack blindly" và gợi ý
    `zipfile`/`io.BytesIO` trong "Suggested Tools" — tức là *intended solve* chạy trong RAM.
  - Dùng **decoy chất lượng cao** (log/csv/json hợp lý, số liệu ngẫu nhiên, `stage_001`) để
    thử tính kỷ luật: chỉ quét signature, không đọc từng file.
  - Tinh tế: tên file/folder **đổi mỗi tầng** ⇒ ai hardcode tên sẽ chết ở tầng 2; phải viết
    vòng lặp tổng quát.
  - ZIP **comment** `X-Pressure-Chain: active` là "metadata breadcrumb" — dạy thói quen đọc
    comment/extra field.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. `unzip -r` mù quáng → đầy đĩa, chậm, dễ tưởng "bomb" và bỏ cuộc.
  2. Đọc hết log/csv để "tìm manh mối" — decoy được sinh ngẫu nhiên, không có flag.
  3. Cố tìm flag ở tầng đầu (không có) hoặc trong `chall.md` (chỉ là brief).
  4. Giả định depth nhỏ (5–10 tầng) rồi bỏ cuộc khi thấy còn tiếp ⇒ thực tế đúng **100 tầng**.
  5. Hardcode `trace_dump_8637.zip` (tên chỉ đúng ở tầng 0).
  6. Bỏ qua ZIP comment nên không nhận ra "chain" là chủ ý.

- ⚡ **Intended vs Unintended**:
  - **Intended**: viết walker đọc trong RAM, theo entry zip duy nhất, tới tầng cuối → flag.
  - **Unintended (mình dùng)**: quét regex flag trên **mọi** entry ở **mọi** tầng ⇒ không phụ
    thuộc tên `final/flag.txt`; cộng thêm sha256 cycle guard (đề phòng biến thể "expansion
    loop") — an toàn hơn cả yêu cầu bài.
  - Không có đường tắt kiểu "strings file ngoài cùng": flag nằm sâu 99 lớp nén.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **Triage tĩnh**: `unzip -l`, `zipinfo -t`, `unzip -z` (đọc comment) — chưa giải nén gì.
2. **Đọc brief**: `unzip -p ... chall.md` (ghi ra stdout, không ghi đĩa).
3. **Lấy tầng 1**: `unzip -p pressure-cooker.zip pressure-cooker/pressure.zip > /tmp/pressure.zip`.
4. **Liệt kê entry**: nhận diện 24 decoy + **1 nested zip**, ghi nhận comment `X-Pressure-Chain`.
5. **Viết walker RAM-only**: `zipfile` + `BytesIO`, cap `file_size` (8 MB/entry), depth cap,
   cycle guard bằng sha256, regex `L3[Mm]0[Nn]\{...\}` trên mọi entry.
6. **Chạy**: in bản đồ 100 tầng; flag xuất hiện ở depth 99 `final/flag.txt`.
7. **Kiểm chứng độc lập**: đọc trực tiếp `final/flag.txt` ở tầng cuối bằng script 5 dòng
   (không dùng walker) → cùng một chuỗi.
8. **Nộp**: `POST /api/v1/challenges/attempt` + `CSRF-Token` → `correct`, 267 TRP.

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/misc/pressure_cooker
python3 solve.py
# [depth   0] pressure-cooker/pressure.zip: 25 entries, 1,050,380 B, comment=b'X-Pressure-Chain: active'
# ... (100 tang)
# [+] FLAG at depth 99 entry final/flag.txt: L3m0n{53bdc987084ccf0ec7747fc9edee1b12}
# [+] Chain length: 100 archives
```
`solve.py`: `open_zip` (BytesIO) → `walk` (recurse theo entry zip duy nhất, cycle guard,
quét flag mọi entry) → in chain map + flag. Không ghi bất kỳ file giải nén nào ra đĩa.

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{53bdc987084ccf0ec7747fc9edee1b12}
```

Bằng chứng:
```
chain   : 100 archives, depth 0..99, comment "X-Pressure-Chain: active" moi tang
tang 99 : 11,844 B, 25 entries, them "final/flag.txt"
submit  -> {"status":"correct","l3mon":{"value":267,"solves":109}}   HTTP 200
```

---

## 06. KIẾN THỨC & BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - Archive lồng nhau: duyệt **in-memory** (`zipfile` + `BytesIO`), chỉ recurse entry archive,
    cap size/depth, cycle guard bằng hash — vừa nhanh vừa không phá đĩa.
  - Đọc **ZIP comment** (`zipfile.comment`, `unzip -z`) trước khi làm gì khác.
  - Quét **signature** (`L3m0n{`, `flag`, magic bytes) trên **mọi** entry thay vì tin vào tên file.
  - Tên file/folder có thể đổi mỗi tầng ⇒ code phải tổng quát ("entry .zip duy nhất").
- 🛠️ **Công cụ**: `unzip -l/-p/-z`, `zipinfo -t`, Python `zipfile` + `io.BytesIO`, `sha256`.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Giải nén đệ quy ra đĩa (chậm, rác, rủi ro).
  - Đọc decoy telemetry để tìm manh mối.
  - Hardcode tên nested zip.
  - Bỏ cuộc sớm vì tưởng chain ngắn.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để** (phía hệ thống ingestion):
  - **Giới hạn độ sâu giải nén** (max nesting depth) và **tổng bytes sau giải nén** + **tỉ lệ
    nén** (compression ratio) trước khi extract.
  - Extract vào **sandbox** với quota disk/inode, timeout CPU, chạy bằng user không quyền.
  - Từ chối archive có **entry chứa archive** khi pipeline không cần (hoặc phải qua scanner
    riêng cho từng tầng).
- 🔒 **Defense-in-depth**:
  - Coi mọi archive upload là **untrusted**: quét malware/YARA + magic-byte validation, không
    tin đuôi file.
  - Log + alert khi một job có "expansion loop"/độ sâu bất thường (chính alert ban đầu của đề).
  - Với dữ liệu cần chuyển nhiều tầng: dùng manifest có **hash + chain-of-custody** để verify
    từng stage, thay vì để cấu trúc thư mục tự mô tả.
