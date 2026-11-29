---
title: "2(-1) Senses"
ctf_event: "CSS_CTF_2026"
category: "osint"
difficulty: "Medium"
points: 30
date: "2026-10-01"
operator: "r00tK1ngX"
flag: "CSSCTF{WHOS_THIS_FLUFFMASTER_MR_Chinaski}"
tags: [osint, audio-forensics, spectrogram, venetian-snares, steganography]
---

# 🚩 [WRITEUP] 2(-1) SENSES (OSINT / FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt cốt lõi**: Thử thách **2(-1) Senses** kết hợp giữa phân tích đa phương tiện (Audio Forensics / Spectrogram Steganography) và điều tra nguồn mở (Cultural OSINT / Electronic Music History). Tác giả cung cấp một file âm thanh hỗn loạn `2senses_puzzle.wav`. Bằng cách phân tích metadata container, ta khôi phục được nửa đầu của chuỗi flag. Kết hợp chuyển đổi miền tần số (FFT Spectrogram) để trực quan hóa tín hiệu, ta tìm thấy chữ `Chinaski` và hình bóng một chú mèo. Điều tra OSINT văn hóa xác định đây là chú mèo nổi tiếng **Mr. Chinaski** của nhạc sĩ breakcore huyền thoại **Venetian Snares** (Aaron Funk) trong album kinh điển *Songs About My Cats*.
- **Mục tiêu**: Giải mã nguồn gốc âm thanh và danh tính thực thể ẩn giấu để hoàn thiện chuỗi cờ.
- **Lỗ hổng / Kỹ thuật chính**: Trích xuất EXIF ID3 metadata $\rightarrow$ Kết xuất FFT Spectrogram $\rightarrow$ Điều tra chéo OSINT âm nhạc điện tử (Venetian Snares / Songs About My Cats).

---

## 02. TRINH SÁT & MỔ XẺ DỮ LIỆU (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Metadata Tệp Tin Âm Thanh
Kiểm tra sơ bộ tệp tin [`2senses_puzzle.wav`](file:///home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/2_senses/src/2senses_puzzle.wav) bằng `file` và `exiftool`:
```bash
file ./src/2senses_puzzle.wav
exiftool ./src/2senses_puzzle.wav
```

Kết quả trích xuất metadata từ trường RIFF INFO:
```diff
@@ EXIF / RIFF INFO METADATA @@
+ File Type: WAV (Microsoft PCM, 16 bit, mono 44100 Hz, 17.0s)
+ Artist (IART): CSSCTF{WHOS_THIS_FLUFFMASTER_MR...
+ Comment (ICMT): }
```
Dấu vết rò rỉ nửa đầu của flag: `CSSCTF{WHOS_THIS_FLUFFMASTER_MR...}` kết thúc bằng dấu `}` ở trường comment. Tác giả đặt ra câu hỏi: *"Who is this fluffmaster Mr...?"*.

### B. Trực Quan Hóa Miền Tần Số (Spectrogram Visual Analysis)
Do tiêu đề bài là `2(-1) Senses` (2 giác quan trừ 1: âm thanh nhưng thực chất là thị giác), ta dùng `ffmpeg` với bộ lọc `showspectrumpic`:
```bash
ffmpeg -i ./src/2senses_puzzle.wav -lavfi showspectrumpic=s=1920x1080:mode=combined:color=rainbow ./src/spectrogram.png
```

```diff
@@ PHÁT HIỆN TÍN HIỆU TRÊN PHỔ QUANG ĐỒ (SPECTROGRAM) @@
+ Dải tần 2450Hz - 3266Hz: Hiển thị dòng chữ rõ nét "Chinaski" (chữ C viết hoa).
+ Dải tần 4000Hz - 16000Hz: Hiển thị silhouette khuôn mặt nghiêng của một chú mèo.
```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
- 🎯 **Ý đồ cốt lõi**:
  - Tác giả lấy cảm hứng từ một trong những Easter Egg âm nhạc nổi tiếng nhất lịch sử breakcore: album *Songs About My Cats* (2001) của **Venetian Snares** (Aaron Funk).
  - Tác phẩm cuối album mang tên *Look* chứa hình ảnh phổ quang đồ chụp các chú mèo của Aaron Funk (gây ra tiếng rè chói tai nếu nghe thuần túy).
  - Tiêu đề `2(-1) Senses` là cách chơi chữ ám chỉ viết tắt **VS** (**V**enetian **S**nares), đồng thời thể hiện nghịch lý: file âm thanh (thính giác) nhưng dữ liệu thực sự lại nằm ở hình ảnh (thị giác).
  - Track 1 của album tên là *Chinaski*, Track 7 mang tên *Fluff Master*.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Cảnh báo âm lượng chói tai dễ khiến người chơi nghĩ tới morse code, DTMF hoặc SSTV.
  - Vấn đề phân biệt chữ hoa/thường: Trong khi tiền tố metadata là `MR...`, chữ trên spectrogram viết theo dạng TitleCase `Chinaski`, tạo thành `MR_Chinaski`.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Đọc metadata RIFF chunk từ tệp wav, lấy tiền tố cờ `CSSCTF{WHOS_THIS_FLUFFMASTER_MR`.
2. **Bước 2**: Xuất ảnh phổ quang đồ (Spectrogram) bằng FFT, phát hiện từ khóa `Chinaski` và hình bóng chú mèo.
3. **Bước 3**: Tìm kiếm OSINT với cụm từ khóa `"Fluff Master"` + `"Chinaski"` $\rightarrow$ Phát hiện album *Songs About My Cats* của nghệ sĩ Venetian Snares.
4. **Bước 4**: Ghép nối chính xác định dạng case-sensitive: `CSSCTF{WHOS_THIS_FLUFFMASTER_MR_Chinaski}`.
5. **Bước 5**: Submit cờ lên CTFd platform và nhận điểm thành công (+30 points).

### 💻 PoC / Exploit Script Hoàn Chỉnh
Chi tiết tại [`solve.py`](file:///home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/2_senses/solve.py).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```ini
[░▒▓█ ⚡ VERIFIED CTFD FLAG CAPTURE █▓▒░]
Recovered Flag: CSSCTF{WHOS_THIS_FLUFFMASTER_MR_Chinaski}
Status: CORRECT (+30 Points)
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Multi-Modal Forensics**: Luôn kết hợp phân tích metadata ngoại vi (container level) trước khi đào sâu vào payload bên trong (stream data).
- 🎨 **Audio Steganography & Spectrograms**: Tần số âm thanh có thể tổng hợp từ ma trận pixel hình ảnh (nghịch đảo Fourier), dẫn tới các hình vẽ bí mật trong dải phổ.
- 🔍 **Cultural & Music OSINT**: Những cái tên kỳ lạ như "Fluff Master" và "Chinaski" trong cùng một ngữ cảnh thường liên kết tới một tác phẩm nghệ thuật hoặc sự kiện văn hóa cụ thể.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Dọn dẹp Metadata**: Trước khi phân phối file media công khai, sử dụng các công cụ làm sạch metadata (`exiftool -all=`, `ffmpeg -map_metadata -1`) để triệt tiêu các trường header nhạy cảm.
- 🔒 **Tầm soát kênh truyền tin mật (Covert Channels)**: Trong các môi trường bảo mật nghiêm ngặt (SCADA, Air-gapped), giám sát tín hiệu âm thanh và sóng âm để phòng tránh rò rỉ dữ liệu qua phổ âm ẩn.
