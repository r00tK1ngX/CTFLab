# 📝 RECON NOTES: steal_a_brainrot (MISC) — L3m0nCTF 2026

## 0. Nguồn
- Challenge ID **46**, `Steal a Brainrot`, Misc, dynamic TRP (394 → 388 TRP lúc nộp), 76 solves lúc nộp, by **Scarly**.
- Archive: `steal_a_brainrot.zip` (password: `brainROT`, 78.8 MB).
- Files bên trong: `challenge_files/chall.mp4` (80.37 MB, 64.83s, 720×1280, 30 fps) và `challenge_files/desc.jpg` (50.57 KB, MD5 `6a98478dea1b9e3c804b357b72e72224` trùng với ảnh mô tả trên CTFd).

## 1. Triage & Loại trừ
- `desc.jpg`: Không có trailing bytes sau `FFD9`, EXIF chỉ có `Orientation=1`, DCT AC histogram đối xứng (không có JSteg/Steghide/F5/OutGuess).
- `chall.mp4` cấu trúc MP4 box:
  - `ftyp` @ `0x0` (32 B)
  - `uuid` @ `0x20` (128 B): UUID `f27db304-c677-40d1-b8e5-f6fe774ff6e3`, payload `This is a test box, please ignore.` (decoy/test box, không có dữ liệu khác).
  - `free` @ `0xa0` (8 B)
  - `mdat` @ `0xa8` (80,312,053 B): 0 byte unreferenced, 0 H.264 SEI NALU, tất cả 3041 AAC packets là CPE bình thường.
  - `moov` @ `0x4c9779d` (57,426 B): metadata Clipchamp (`https://clipchamp.com`).

## 2. Phát hiện cốt lõi
- Video là clip "TOP 20 Brainrot Animals" bị chèn **20 đoạn nhiễu censor** (~0.53s / 16–19 frames mỗi đoạn, kèm âm thanh beep 1000 Hz).
- Mỗi đoạn nhiễu là khung hình đen với vùng nhiễu ngẫu nhiên ở giữa (`720×405`, `y=437..842`), tỷ lệ điểm trắng ~76.7%. Nhìn đơn lẻ hoàn toàn không đọc được.
- Phân tích tương quan chéo 2D FFT giữa 20 đoạn nhiễu cho thấy toàn bộ 20 đoạn chia sẻ **cùng một nền nhiễu gốc**, nhưng bị dịch dọc theo trục Y một lượng `dy ∈ [-8, 21]` tương ứng theo thứ tự xếp hạng 1..20, trong khi phần chữ ở giữa giữ nguyên tọa độ màn hình (nhiễu bên trong chữ khác với nền).
- Căn chỉnh 20 burst theo `dy`, lấy đa số để khôi phục nền nhiễu gốc `master`, rồi XOR từng burst với `master` và lọc trung bình 7×7 sẽ hiện rõ chuỗi hex 16 ký tự:
  `FD88E5AE41ACAA44`

## 3. Flag & Xác nhận server-side
```
L3m0n{FD88E5AE41ACAA44}
```
```
POST /api/v1/challenges/attempt {"challenge_id":46,"submission":"L3m0n{FD88E5AE41ACAA44}"}
-> {"status":"correct","message":"Correct","l3mon":{"value":388,"solves":76,...}} HTTP 200
```
