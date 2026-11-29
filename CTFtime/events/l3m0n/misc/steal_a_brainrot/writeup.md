---
title: "Steal a Brainrot"
ctf_event: "l3m0n"
category: "misc"
difficulty: "Medium"
points: 388
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{FD88E5AE41ACAA44}"
tags: [misc, video-stego, visual-crypto, static-noise, fft]
---

# 🚩 [WRITEUP] Steal a Brainrot (MISC)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Video thử thách `chall.mp4` giấu một chuỗi hex 16 ký tự bên trong 20 đoạn nhiễu tĩnh (static noise illusion) kèm tiếng beep 1000 Hz. Bằng cách căn chỉnh độ dịch dọc (`dy`) của các đoạn nhiễu qua 2D FFT cross-correlation và XOR loại bỏ nền nhiễu chung, thông điệp ẩn `FD88E5AE41ACAA44` hiện ra rõ ràng.
- **Mục tiêu**: Khôi phục chuỗi token ẩn trong `chall.mp4` để ghép thành flag `L3m0n{...}`.
- **Kỹ thuật chính**: Visual cryptography / motion-static noise concealment (ẩn văn bản trong ảnh nhiễu ngẫu nhiên có nền dịch chuyển).

---

## 02. TRINH SÁT & MỔ XẺ DỮ LIỆU (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu
Giải nén archive với mật khẩu `brainROT` thu được:
- `src/desc.jpg` (50.57 KB): Ảnh meme "ABSOLUTE BRAINROT", trùng MD5 với ảnh mô tả trên CTFd, cấu trúc JPEG/DCT sạch.
- `src/chall.mp4` (80.37 MB, 64.83s, `720x1280` @ 30 fps): Video "TOP 20 Brainrot Animals".

Kiểm tra cấu trúc MP4 (`ftyp`, `uuid`, `free`, `mdat`, `moov`) phát hiện một `uuid` box tại `0x20` (`f27db304-c677-40d1-b8e5-f6fe774ff6e3`) chứa chuỗi `This is a test box, please ignore.` — đây là decoy/test box. Toàn bộ `mdat` không có byte dư, không có SEI NALU hay AAC DSE ẩn.

### B. Phát Hiện 20 Phân Đoạn Nhiễu
Khi kiểm tra chuyển cảnh và phổ âm thanh:
- Tại 20 mốc thời gian chuyển tiếp giữa các nhân vật (6.03s → 64.30s), video chèn các đoạn nhiễu tĩnh dài ~0.53s (16–19 frames) kèm âm thanh beep `1000 Hz`.
- Mỗi đoạn có viền đen trên/dưới và khối nhiễu trắng/đen `720×405` (`y=437..842`) ở giữa (~76.7% pixel trắng).

### C. Căn Chỉnh & Giải Mã Nhiễu
Khi kiểm tra tương quan chéo 2D bằng FFT giữa các burst:
- Toàn bộ 20 đoạn nhiễu dùng chung một mẫu nhiễu nền, bị dịch dọc `dy` từ `-8` đến `+21` pixel.
- Phần chữ ẩn ở giữa giữ nguyên vị trí màn hình nhưng mẫu nhiễu bên trong chữ khác với nền.
- Khi dịch từng burst về cùng hệ quy chiếu, lấy đa số pixel để dựng lại nền chuẩn `master`, sau đó tính `burst[i] XOR master` và làm mịn với bộ lọc trung bình `7×7`, dòng chữ ẩn hiện ra rõ nét:
  ```text
  FD88E5A
  E41ACAA
  44
  ```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
- Ý tưởng dựa trên hiệu ứng ảo giác chữ ẩn trong nhiễu tĩnh (nhìn một khung hình tĩnh chỉ thấy nhiễu trắng/đen, nhưng khi đối chiếu/XOR các khung hình dịch chuyển nền, mắt người hoặc phép trừ nền sẽ thấy chữ).
- `uuid` box `"This is a test box, please ignore."` và ảnh `desc.jpg` đóng vai trò đánh lạc hướng nếu người chơi chỉ chạy `strings` hoặc kiểm tra metadata mà bỏ qua phân tích khung hình video.

---

## 04. EXPLOIT / SOLUTION SCRIPT
Xem [solve.py](solve.py). Chạy:
```bash
python3 solve.py
```

---

## 05. VERIFICATION
```bash
cat flag.txt
# L3m0n{FD88E5AE41ACAA44}
```
Đã nộp lên server CTFd (`challenge_id=46`) và nhận phản hồi HTTP 200 `status: "correct"`.
