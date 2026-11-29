# 📝 RECON NOTES: pressure_cooker (MISC) — L3m0nCTF 2026

## 0. Nguồn
- Challenge id **73**, `PRESSURE COOKER`, Misc, dynamic TRP (276 → 267 TRP lúc nộp),
  107 solves khi bắt đầu / 109 khi nộp.
- File: `src/pressure-cooker.zip` (1,050,350 B)
  sha256 `9c24a278e5f475a971907d99f6f1bb5ba5f7d707454e8fbb766cdcc40354df21`
- Brief: "Do not unpack everything blindly. Inspect the container, understand how stages are
  linked, and determine what is hidden at the end of the chain."

## 1. Triage an toàn (KHÔNG giải nén bừa)
```bash
unzip -l pressure-cooker.zip        # 2 entry: pressure-cooker/{pressure.zip, chall.md}
zipinfo -t pressure-cooker.zip      # 2 files, 1,052,182 B uncompressed  -> chua no
unzip -p pressure-cooker.zip pressure-cooker/chall.md    # doc brief, khong ghi ra dia
```
Bên trong `pressure.zip`: **25 entry**, trong đó:
- 24 file "telemetry / log / cache / report / diagnostics" nhỏ (49 B – 3.4 KB) — **decoy**,
  nội dung kiểu `Pipeline Stage 001 Execution Summary`, `sensor_id=SENS_xxx` …
- **1 entry .zip duy nhất**: `backups/trace_dump_8637.zip` (1,039,599 B) — chính là "stage"
  kế tiếp.

`pressure.zip` có **ZIP comment**: `X-Pressure-Chain: active` (hint: chain nằm trong comment).

## 2. Bản đồ chain (đo bằng walker, depth 0..99)
Mỗi tầng: **vẫn 25 entry**, tên folder + tên nested zip **đổi ngẫu nhiên** mỗi tầng
(`telemetry/cache_export_b755.zip`, `logs/spool_batch_f4a9.zip`, …), kích thước giảm đều
~10.7 KB/tầng:
```
depth  0  1,050,380  backups/trace_dump_8637.zip
depth  1  1,039,599  reports/telemetry_batch_20bd.zip
...
depth 50    520,994  reports/container_sync_b2a9.zip
...
depth 95     52,349  telemetry/trace_dump_d9ce.zip
depth 96     42,343  backups/container_sync_1e6d.zip
depth 97     32,178  logs/container_sync_2895.zip
depth 98     21,865  exports/container_sync_0fbf.zip
depth 99     11,844  (KHONG con nested zip)  <-- tang cuoi
```
Tất cả các tầng đều mang comment `X-Pressure-Chain: active`; `misc/notes.txt` ở tầng cuối ghi
`partition 100` (khớp 100 tầng), `diagnostics/diagnostic.txt` ghi `stage 100`.

## 3. Tầng cuối (depth 99)
Có thêm entry **`final/flag.txt`** (40 byte) — các tầng trước không có:
```
L3m0n{53bdc987084ccf0ec7747fc9edee1b12}
```

## 4. Đường đi an toàn (những gì đã làm)
- Chỉ giải nén **trong RAM**: `zipfile.ZipFile(io.BytesIO(data))` cho từng tầng, không ghi
  100×25 file ra đĩa (≈ hàng trăm MB rác + rủi ro zip bomb).
- Chỉ đọc entry có `file_size` nhỏ (cap 8 MB/entry), bỏ qua entry nén phình bất thường.
- Đi theo **duy nhất** entry `.zip` mỗi tầng; **giới hạn depth** (400) và **phát hiện cycle**
  bằng sha256 của từng archive (đề phòng "compounding expansion loops").
- Quét regex `L3[Mm]0[Nn]\{...\}` trên **mọi** entry ở mọi tầng ⇒ bắt được cả khi flag nằm
  trong file không phải tên `flag`.
- Kết quả: 100 archive, depth 99, flag ở `final/flag.txt`.

## 5. Nộp & xác nhận (server-side)
```
POST /api/v1/challenges/attempt {"challenge_id":73,"submission":"L3m0n{53bdc987084ccf0ec7747fc9edee1b12}"}
-> {"status":"correct","l3mon":{"value":267,"solves":109,...}}   HTTP 200
```

## 6. Bẫy / ghi chú
- Tên entry/folder đổi mỗi tầng ⇒ **không** thể hardcode `backups/trace_dump_*.zip`; phải
  chọn "entry .zip duy nhất".
- 24 file decoy mỗi tầng rất "thật" (log, csv, json, bin) — nếu grep/đọc hết bằng mắt sẽ lãng
  phí; flag chỉ xuất hiện ở tầng cuối.
- Giải nén đệ quy bằng `unzip -r`/`7z x` sẽ tạo hàng trăm MB và rất dễ chạm giới hạn inode/disk.
- ZIP **comment** là metadata dễ bị bỏ qua: `unzip -z pressure-cooker.zip` / `zipfile.comment`.
- `zipinfo -t` trước khi giải nén là bước bắt buộc để biết quy mô.
