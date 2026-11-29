---
title: "ghost_frequency"
ctf_event: "CSS_CTF_2026"
category: "forensics"
difficulty: "Hard"
points: 344
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{th3_gh0st_fr3qu3ncy_w4s_n3v3r_s1l3nt}"
tags: [forensics, sstv, bell202, afsk, fec, parity, crc32, gzip, tar]
---

# 🚩 [WRITEUP] Ghost Frequency (FORENSICS - 344 PTS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt cốt lõi**: Bài thi mô phỏng quá trình điều tra vật chứng hộp đen bảo trì của trạm không gian `KBR-17` sau sự kiện "The Severance". Tệp vật chứng âm thanh `KBR17_blackbox.wav` (22 MB, Stereo PCM @ 48000 Hz, 115.2s) là một bản ghi ghép kênh (Multiplexed Transmission) chứa 2 luồng tín hiệu song song. Lỗ hổng cốt lõi và chuỗi giải mã là sự kết hợp đa tầng: giải mã truyền hình quét chậm (**SSTV Martin M1**) trên kênh trái để thu thập thông số kỹ thuật và bảng băm có thẩm quyền; tự xây dựng bộ giải điều chế sóng vô tuyến tần số **Bell 202 AFSK** (1200 baud, UART 8N1) trên kênh phải; lọc bỏ gói tin truyền lại bị lỗi thời (**Stale Retries**); ứng dụng đại số boolean khôi phục 2 khối dữ liệu bị mất qua khối chẵn lẻ (**Forward Error Correction - Parity XOR**); và sửa chữa header **Gzip Magic Bytes (0x1F8B)** bị xóa để bung tệp lưu trữ tar chứa bức điện cứu nạn.
- **Mục tiêu**: Thu hồi bức điện khẩn cấp được mã hóa bên trong hộp đen `KBR-17` tại tệp `NX-771/final_message.txt`.
- **Lỗ hổng / Kỹ thuật chính**: Stereo Demuxing $\to$ SSTV Demodulation $\to$ Bell 202 FSK Demodulation via Hilbert Transform $\to$ UART 8N1 Clock Sync $\to$ CRC32 Validation $\to$ FEC Parity XOR Carving $\to$ Gzip Header Repair $\to$ POSIX Tar Decompression.

---

## 02. TRINH SÁT & MỔ XẺ TÍN HIỆU (RECON & SIGNAL ANALYSIS)

### A. Triage Ban Đầu (Audio Physical Properties)
Kiểm tra metadata và đặc tính vật lý của tệp vật chứng:
```bash
file ./src/KBR17_blackbox.wav
exiftool ./src/KBR17_blackbox.wav
```

```yaml
audio_telemetry:
  format: "RIFF (little-endian) data, WAVE audio, Microsoft PCM, 16 bit, stereo 48000 Hz"
  channels: 2 (Left / Right)
  sample_rate: 48000 Hz
  total_samples: 5529608
  duration: "115.20 seconds (~1 phút 55 giây)"
  file_size: "22,118,476 bytes (~22 MB)"
```

### B. Mổ Xẻ Kênh 1 (Left Channel - Visual Diagnostics)
- Tách kênh trái bằng SoX:
  ```bash
  sox ./src/KBR17_blackbox.wav ./src/ch1.wav remix 1
  ```
- Phân tích phổ Spectrogram:
  - Tín hiệu liên tục kéo dài ~114 giây.
  - Tần số đồng bộ (Sync pulse) liên tục tại `1200 Hz`.
  - Dải quét màu biến thiên liên tục trong khoảng `1500 Hz - 2300 Hz`.
  - Đây là đặc trưng kinh điển của chuẩn truyền hình quét chậm **SSTV (Slow Scan Television)**, cụ thể là chế độ **Martin M1** (thời gian truyền quét chuẩn: 114 giây).
- Giải mã SSTV bằng thư viện `sstv` trong Python:
  ```python
  import sstv
  images = sstv.decode_from_wav("./src/ch1.wav")
  images[0].save("./src/sstv_console.png")
  ```
- Kết quả thu được hình ảnh bảng điều khiển bảo trì trạm không gian (`KBR-17 // RECOVERY CONSOLE`):
  ```text
  KBR-17 // RECOVERY CONSOLE
  SESSION: NX-771
  PACKET BUS: BELL202 / 1200 / 8N1
  DATA FIELD: BASE64    BLOCK=1024
  ARCHIVE: GZIP    MAGIC=1F8B
  ARCHIVE_BYTES: 5757

  FEC A: D0 ^ D1 ^ D2 ^ D3 = PA
  FEC B: D4 ^ D5 ^ D6 ^ D7 = PB
  ^ means bytewise XOR

  AUTHORITATIVE CRC32:
  D0 A66FEFC8    D4 D6CCE79E
  D1 7C3DCD2A    D5 6B9F6550
  D2 1812F5CD    D6 2A18C562
  D3 BB1810C0    D7 3D924BBF

  RETRIES MAY CONTAIN STALE DATA.
  TRIM REASSEMBLY TO ARCHIVE_BYTES.
  ```

### C. Mổ Xẻ Kênh 2 (Right Channel - Low-Rate Packet Telemetry)
- Tách kênh phải bằng SoX:
  ```bash
  sox ./src/KBR17_blackbox.wav ./src/ch2.wav remix 2
  ```
- Đối chiếu với thông số thu được từ Kênh 1:
  - Chuẩn điều chế: **Bell 202 AFSK** (Audio Frequency Shift Keying).
  - Tần số Mark (Bit 1): `1200 Hz`.
  - Tần số Space (Bit 0): `2200 Hz`.
  - Tần số trung tâm (Center): `1700 Hz`.
  - Tốc độ truyền: `1200 baud`.
  - Khung truyền: `8N1` (1 start bit = Space, 8 data bits LSB first, 1 stop bit = Mark).
- Chu kỳ mỗi bit dữ liệu:
  $$T_{\text{bit}} = \frac{1}{1200} \text{ s} \implies \text{Samples per bit} = \frac{48000 \text{ samples/s}}{1200 \text{ baud}} = 40.0 \text{ samples}$$

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

### 🎯 Ý Đồ Sâu Xa Của Tác Giả (Intended Pedagogical Goal)
1. **Phá vỡ thói quen dùng tool mù quáng (Black-box Tooling Reliance)**:
   - Các công cụ thông dụng như `multimon-ng` được thiết kế mặc định cho chuẩn tần số vô tuyến nghiệp dư AX.25 (1200/2200 Hz nhưng dùng mã hóa NRZI và cờ đóng gói HDLC `0x7E`). Nếu người chơi ném thẳng file WAV vào `multimon-ng` hay `minmodem`, chương trình sẽ không thể bóc tách do bài thi sử dụng định dạng khung UART 8N1 phi chuẩn đóng gói Base64.
   - Tác giả muốn thí sinh phải **hiểu tường tận bản chất toán học của tín hiệu viễn thông (Digital Signal Processing - DSP)**: tự viết giải điều chế bằng biến đổi Hilbert để trích xuất tần số tức thời và xây dựng máy trạng thái UART clock-synchronous.
2. **Mô phỏng chân thực hệ thống viễn trắc hàng không vũ trụ (Avionics / Aerospace Blackbox)**:
   - Trong vệ tinh và hộp đen ngoài đời, kênh hình ảnh thị giác (SSTV) thường đóng vai trò là "Metadata Out-of-band / Diagnostic Channel" để cứu nạn khi giao thức mạng chính bị hỏng.
   - Kênh dữ liệu chính (Bell 202) mang payload nhưng bị phân mảnh và nhiễu do mất sóng.
3. **Bài học về độ toàn vẹn và sửa lỗi chuyển tiếp (Forward Error Correction - FEC)**:
   - Tác giả cố tình làm rớt gói $D2$ và $D5$ trên đường truyền không gian.
   - Thí sinh bắt buộc phải hiểu thuật toán bảo toàn chẵn lẻ (Parity Check / RAID-5 logic) để giải phương trình XOR byte-by-byte.
4. **Kiểm tra tính nhất quán (Authoritative Integrity Verification)**:
   - Tác giả cố tình phát lại gói tin $D6$ hai lần: lần 1 là dữ liệu rác/cũ ($CRC = \text{C04CF7F5}$), lần 2 mới là bản cập nhật chuẩn ($CRC = \text{2A18C562}$). Thí sinh nếu chỉ lấy gói tin đầu tiên thấy được sẽ giải nén thất bại.

### 🕳️ Bẫy Tâm Lý & Rabbit Holes Tác Giả Đã Gài
- **Bẫy 1: Tệp stereo nguyên khối**: Người mới thường mở file trong Audacity hoặc chạy tool trên file gốc mà không tách 2 kênh (Left/Right). Khi 2 kênh bị trộn lẫn, sóng SSTV đè lên sóng Bell 202 khiến tín hiệu bị phá hủy hoàn toàn.
- **Bẫy 2: Stale Retries của D6**: Tác giả gài bẫy cảnh báo `"Engineers warned damaged uplink may have retried stale data"`. Gói $D6$ Retry 1 có định dạng hoàn toàn hợp lệ nhưng mang dữ liệu cũ. Nếu không đối chiếu với bảng Authoritative CRC32 từ màn hình SSTV, việc tính toán Parity cho $D5$ sẽ lập tức bị sai lệch theo hiệu ứng tuyết lở (Avalanche Effect).
- **Bẫy 3: Corrupted Gzip Magic Byte**: Tác giả xóa 2 byte đầu tiên của khối $D0$ thành `0x00 0x00` thay vì `0x1F 0x8B`. Nếu chỉ dùng lệnh `tar -xf` hoặc `gunzip` thông thường, hệ thống sẽ báo lỗi `Not a gzipped file`. Bảng điều khiển SSTV đã ghi rõ `ARCHIVE: GZIP MAGIC=1F8B` chính là chỉ dẫn bắt buộc phải vá header.
- **Bẫy 4: Ký tự mờ trên màn hình SSTV**: Font chữ raster trong ảnh SSTV có ký tự `3D924BBF` nhìn gần giống `3D9248BF` (chữ B nhìn như số 8). Tác giả thử thách độ nhạy bén của thí sinh khi đối chiếu giữa Wire CRC thực tế và hình ảnh chẩn đoán.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Demuxing & Giải Mã Kênh Thị Giác (SSTV)
Tách kênh 1 và dùng thuật toán giải mã SSTV Martin M1 để thu về ma trận cấu hình:
$$\text{PA} = D0 \oplus D1 \oplus D2 \oplus D3$$
$$\text{PB} = D4 \oplus D5 \oplus D6 \oplus D7$$

### Bước 2: Xây Dựng Bộ Giải Điều Chế Bell 202 Bằng Python DSP
Tín hiệu âm thanh $x(t)$ được đưa qua phép biến đổi Hilbert để tạo tín hiệu giải tích:
$$z(t) = x(t) + j \cdot \mathcal{H}\{x(t)\} = A(t) e^{j \phi(t)}$$
Tần số tức thời được tính theo đạo hàm pha mở rộng (unwrapped phase):
$$f(t) = \frac{1}{2\pi} \frac{d\phi(t)}{dt} \approx \frac{f_s}{2\pi} \Delta \phi[n]$$

Ngưỡng phân định nhị phân:
$$b[n] = \begin{cases} 1 & \text{nếu } f(n) < 1700 \text{ Hz (Mark - 1200 Hz)} \\ 0 & \text{nếu } f(n) > 1700 \text{ Hz (Space - 2200 Hz)} \end{cases}$$

Áp dụng bộ giải mã UART 8N1:
- Bắt cạnh xuống (Falling Edge $1 \to 0$) của Start bit.
- Trích xuất 8 bit tại các điểm tâm xung nhịp: $t_k = \text{start} + (1.5 + k) \times 40$ mẫu ($k = 0 \dots 7$).
- Kiểm tra Stop bit tại $t_{\text{stop}} = \text{start} + 9.5 \times 40$ mẫu.

### Bước 3: Lọc Gói Tin & Tái Tạo Khối Dữ Liệu Thiếu (Parity Math)
Trích xuất các gói tin `NXPKT` của session `NX-771`:
1. Gói $D0, D1, D3, PA$ hợp lệ $\implies$ Khôi phục khối $D2$:
   $$D2 = D0 \oplus D1 \oplus D3 \oplus PA \implies \text{CRC32} = \text{1812F5CD} \quad (\text{Khớp 100\%})$$
2. Gói $D6$ có 2 bản tin:
   - Retry 1: $\text{CRC} = \text{C04CF7F5}$ (Bị loại bỏ do không khớp bảng băm).
   - Retry 2: $\text{CRC} = \text{2A18C562}$ (Khớp bảng băm).
3. Gói $D4, D6 \text{ (Retry 2)}, D7, PB$ hợp lệ $\implies$ Khôi phục khối $D5$:
   $$D5 = D4 \oplus D6 \oplus D7 \oplus PB \implies \text{CRC32} = \text{6B9F6550} \quad (\text{Khớp 100\%})$$

### Bước 4: Vá Header Gzip & Bung Tệp Lưu Trữ Tar
- Ghép nối tuần tự: $D0 + D1 + D2 + D3 + D4 + D5 + D6 + D7$ (Tổng: 8192 bytes).
- Cắt dữ liệu về đúng độ dài quy định trong SSTV: `5757 bytes`.
- Vá lại 2 byte đầu tiên:
  ```python
  archive_bytes[0] = 0x1F
  archive_bytes[1] = 0x8B
  ```
- Giải nén GZIP thu được tệp POSIX tar archive (10240 bytes).
- Đọc nội dung `NX-771/final_message.txt` thu về flag.

---

### 💻 Mã Nguồn Khai Thác Tự Động Toàn Phần (`solve.py`)
```python
#!/usr/bin/env python3
"""
Forensics Solver for 'Ghost Frequency' [Forensics] (344 pts)
Event: CSS CTF 2026: Return of Nexus
Author: r00tK1ngX (Team: DTU_CTF)
"""

import os
import re
import zlib
import gzip
import base64
import tarfile
import wave
import numpy as np
from scipy.signal import hilbert

SRC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
WAV_PATH = os.path.join(SRC_DIR, "KBR17_blackbox.wav")
CH2_PATH = os.path.join(SRC_DIR, "ch2.wav")

def extract_channel2():
    if not os.path.exists(CH2_PATH):
        with wave.open(WAV_PATH, "rb") as w:
            n_channels = w.getnchannels()
            fs = w.getframerate()
            raw = w.readframes(w.getnframes())
        data = np.frombuffer(raw, dtype=np.int16).reshape(-1, n_channels)
        ch2_data = data[:, 1].tobytes()
        with wave.open(CH2_PATH, "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(fs)
            out.writeframes(ch2_data)

def solve():
    extract_channel2()
    with wave.open(CH2_PATH, "rb") as w:
        fs = w.getframerate()
        raw = w.readframes(w.getnframes())

    audio = np.frombuffer(raw, dtype=np.int16).astype(float)
    audio /= np.max(np.abs(audio))

    # Tần số tức thời bằng biến đổi Hilbert
    analytic = hilbert(audio)
    freq = np.diff(np.unwrap(np.angle(analytic))) / (2 * np.pi) * fs
    kernel = np.ones(11) / 11
    freq_s = np.convolve(freq, kernel, mode="same")
    b = (freq_s < 1700).astype(int)

    # Máy trạng thái giải mã UART 8N1 (1200 baud @ 48000 Hz -> 40 samples/bit)
    spb = 40
    bytes_out = []
    i = 0
    n = len(b)
    while i < n - 10 * spb:
        if b[i] == 1 and b[i + 1] == 0:
            if b[i + 1 + int(0.5 * spb)] != 0:
                i += 1
                continue
            byte_val = 0
            for bit_i in range(8):
                bit = b[i + 1 + int((1.5 + bit_i) * spb)]
                byte_val |= (bit << bit_i)
            if b[i + 1 + int(9.5 * spb)] == 1:
                bytes_out.append(byte_val)
                i += int(9.5 * spb)
            else:
                i += 1
        else:
            i += 1

    full_text = bytes(bytes_out).decode("latin1", errors="ignore")
    lines = [l.strip() for l in full_text.split("\n") if l.strip()]

    packets = {}
    for line in lines:
        if "SESSION=NX-771" not in line:
            continue
        parts = line.split("|")
        pdict = {p.split("=", 1)[0]: p.split("=", 1)[1] for p in parts[1:] if "=" in p}
        ptype = pdict.get("TYPE")
        data_raw = base64.b64decode(pdict.get("DATA", ""))
        wire_crc = pdict.get("WIRECRC")
        if ptype == "DATA":
            seq = int(pdict["SEQ"])
            # Lọc bỏ bản tin lỗi thời (Stale Retry) của D6
            if seq == 6 and wire_crc != "2A18C562":
                continue
            packets[f"D{seq}"] = data_raw
        elif ptype == "PARITY":
            packets[f"P{pdict['GROUP']}"] = data_raw

    def xor_bytes(*arrs):
        res = bytearray(len(arrs[0]))
        for a in arrs:
            for idx in range(len(res)):
                res[idx] ^= a[idx]
        return bytes(res)

    # Khôi phục D2 và D5 bằng đại số Boolean XOR
    packets["D2"] = xor_bytes(packets["D0"], packets["D1"], packets["D3"], packets["PA"])
    packets["D5"] = xor_bytes(packets["D4"], packets["D6"], packets["D7"], packets["PB"])

    # Ghép nối stream và vá Gzip Magic (0x1F, 0x8B)
    archive_data = bytearray(b"".join(packets[f"D{i}"] for i in range(8))[:5757])
    archive_data[0] = 0x1F
    archive_data[1] = 0x8B

    tar_bytes = gzip.decompress(bytes(archive_data))
    tar_path = os.path.join(SRC_DIR, "decompressed.bin")
    with open(tar_path, "wb") as f:
        f.write(tar_bytes)

    with tarfile.open(tar_path, "r") as t:
        f = t.extractfile("NX-771/final_message.txt")
        content = f.read().decode()

    match = re.search(r"CSSCTF\{[^}]+\}", content)
    if match:
        flag = match.group(0)
        print("[+] Flag recovered:", flag)
        return flag

if __name__ == "__main__":
    solve()
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
NEXUS EMERGENCY TRANSMISSION
KBR-17 // SESSION NX-771

The Severance did not erase every transmission.
Some signals survived only because the relay kept redundant fragments.

CSSCTF{th3_gh0st_fr3qu3ncy_w4s_n3v3r_s1l3nt}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

### 🧠 Những Gì Tôi Học Được (Investigator Takeaways):
1. **Làm chủ xử lý tín hiệu số (DSP) bằng lập trình**:
   - Thay vì loay hoay tìm công cụ GUI hay tool có sẵn trên mạng (dễ bị treo hoặc không hỗ trợ định dạng phi chuẩn), việc hiểu giải thuật biến đổi Hilbert để tính pha tức thời $\phi(t)$ và đạo hàm tần số $f(t)$ giúp tôi giải quyết mọi bài toán FSK một cách linh hoạt, chính xác và có thể tự động hóa 100%.
2. **Kỹ thuật đồng bộ xung nhịp (Clock Drift & Sampling Mechanics)**:
   - Hiểu sâu sắc cơ chế truyền thông không đồng bộ (Asynchronous Serial UART): Bit Start bắt buộc phải lấy mẫu tại giữa chu kỳ ($0.5 \times T_{\text{bit}}$) để loại trừ nhiễu chuyển trạng thái, các bit dữ liệu lấy mẫu tại $1.5, 2.5, \dots$, và Stop bit phải được xác thực ở cuối khung để chống trôi xung nhịp (Clock Drift).
3. **Giá trị thực tiễn của mã hóa bù trừ lỗi (Parity / FEC)**:
   - Thấy được ứng dụng thực tế sống động của phép toán XOR trong kỹ thuật lưu trữ RAID và truyền thông không gian: Chỉ cần 1 khối bù trừ $P$, ta có thể khôi phục nguyên vẹn 100% dữ liệu của bất kỳ khối nào bị mất trong nhóm mà không cần truyền lại toàn bộ tệp.
4. **Tính kỷ luật trong kiểm định dữ liệu**:
   - Luôn kiểm tra đối chiếu mã băm tính toàn vẹn (CRC32/SHA256) khi làm việc với hệ thống có cơ chế truyền lại (Retransmission). Dữ liệu nhận được sau chưa chắc đã là dữ liệu đúng nếu không có chứng thực từ phía phát.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

### 🛡️ Cách Thiết Kế Hệ Thống Truyền Tin Không Gian An Toàn & Tin Cậy:
1. **Chống giả mạo và bảo vệ tính toàn vẹn cấp độ gói (Cryptographic Frame Authentication)**:
   - Chỉ sử dụng CRC32 là không đủ vì CRC32 chỉ phát hiện lỗi ngẫu nhiên (transmission noise), không có tính chất mật mã học. Kẻ tấn công trên đường truyền có thể dễ dàng giả mạo hoặc thay thế gói tin bằng cách tính lại CRC32 hợp lệ.
   - **Giải pháp**: Bổ sung mã xác thực thông điệp HMAC-SHA256 hoặc chữ ký số Ed25519 cho từng gói `NXPKT`.
2. **Loại bỏ nguy cơ Stale Retry bằng Sequence Monotonicity**:
   - Giao thức truyền tin cần áp dụng số thứ tự tăng dần đơn điệu (Monotonic Packet Counter) kết hợp với timestamp có chữ ký. Trạm thu chỉ chấp nhận các gói tin có sequence lớn hơn gói đã nhận gần nhất để triệt tiêu hoàn toàn tấn công phát lại (Replay Attack) hoặc nhầm lẫn dữ liệu cũ.
3. **Mã hóa kênh truyền hoàn chỉnh (End-to-End Encryption)**:
   - Toàn bộ nội dung lưu trữ trước khi đưa vào bộ điều chế Bell 202 phải được mã hóa bằng AES-256-GCM hoặc ChaCha20-Poly1305. Bức điện khẩn cấp không được để lộ dưới dạng plain text hay nén tar đơn thuần nhằm ngăn chặn các trạm nghe lén vô tuyến thu thập tin tức tình báo.
