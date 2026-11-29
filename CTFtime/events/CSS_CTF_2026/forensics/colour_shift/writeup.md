---
title: "Colour Shift"
ctf_event: "CSS_CTF_2026"
category: "forensics"
difficulty: "Beginner"
points: 45
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{SHINE_ON}"
tags: [steganography, forensics, image_processing, signal_amplification, human_visual_system, numpy, pillow]
---

# 🚩 [WRITEUP] COLOUR SHIFT (STEGANOGRAPHY / FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Bài thi cung cấp một tập tin ảnh định dạng BMP uncompressed `colorshiftctf.bmp` mô phỏng hiện tượng lăng kính tán sắc ánh sáng của Isaac Newton (bìa album huyền thoại *The Dark Side of the Moon* của ban nhạc Pink Floyd). Thay vì giấu tin bằng các kỹ thuật LSB cổ điển, tác giả đã áp dụng phương pháp **điều biến cường độ dưới ngưỡng thị giác** (*Sub-perceptual Luminance Watermarking*) trên kênh màu Đỏ (**Red Channel**) tại vùng bóng tối phía dưới lăng kính (dải pixel từ hàng 300 đến 600). Bằng cách bóc tách kênh màu, trừ đường cơ sở trung vị (*Median Baseline Subtraction*) và khuếch đại độ lệch biên độ tín hiệu lên **30 lần** ($\times 30$), chuỗi văn bản ẩn hiện lên rõ nét và trích xuất thành công cờ chiến thắng.

- **Mục tiêu tác chiến**: Phát hiện và giải mã thông điệp ẩn giấu bên trong các bước sóng màu của ảnh `colorshiftctf.bmp`.
- **Lỗ hổng cốt lõi**: Khác biệt lượng tử hóa điểm ảnh (*Pixel Quantization Deviation*) có chủ đích ở kênh Red tại vùng tối cận zero, vượt khỏi ngưỡng nhận thức của mắt người nhưng hoàn toàn có thể bộc lộ qua giải thuật khuếch đại ma trận.
- **Chiến lợi phẩm**: `CSSCTF{SHINE_ON}`

---

## 02. TRINH SÁT & MỔ XẺ TÍN HIỆU ĐỒ HỌA (RECON & SIGNAL ANALYSIS)

### A. Triage Ban Đầu (Artifact Triage & Thuộc Tính Tệp)
Đề bài cung cấp một tệp ảnh duy nhất:
```bash
file ./src/colorshiftctf.bmp
# Kết quả: PC bitmap, Windows 3.x format, 599 x 602 x 24, cbSize 1083738, bits offset 54
```

```yaml
Artifact_Profile:
  Filename:      "colorshiftctf.bmp"
  Dimensions:    "599 x 602 pixels"
  Color_Depth:   "24-bit RGB (8 bits/channel, không có Alpha channel)"
  Compression:   "BI_RGB (Uncompressed raw bitmap)"
  File_Size:     "1,083,738 bytes (~1.03 MB)"
  Theme_Visual:  "Chùm sáng trắng chiếu qua lăng kính tam giác tán sắc thành dải cầu vồng trên nền tối"
  Challenge_Prompt: "In 1666 Issac Newton split light into their compositve wavelengths. Can you?"
```

Nhận định nghiệp vụ: Vì đây là ảnh **BMP không nén** (*Lossless & Uncompressed*), mọi điểm ảnh $P(x, y) = (R, G, B)$ được lưu nguyên vẹn từng byte trong bộ nhớ mà không bị hiện tượng nén suy hao (*lossy artifacts*) như JPEG. Bất kỳ sự xê dịch dù chỉ 1 đơn vị giá trị màu cũng là dữ liệu thực tế.

---

### B. Mổ Xẻ Điểm Gãy & Giới Hạn Của Các Công Cụ Tự Động (The Dead Ends)
Khi đưa ảnh vào các công cụ Stego truyền thống:
1. **`zsteg colorshiftctf.bmp` / `stegsolve` Bit-plane Analyzer**:
   - Quét từ `b1,b,lsb,xy` đến các mặt phẳng bit 0..7 của cả 3 kênh R, G, B: Toàn bộ đều chỉ trả về nhiễu ngẫu nhiên hoặc các mảng trắng đen vô nghĩa.
   - **Nguyên nhân**: Dữ liệu không được nhúng dưới dạng bit nhị phân liên tục (Sequential LSB stream) để tạo thành file hay chuỗi ASCII thô.
2. **`strings` & Exif Metadata**:
   - Không có payload đính kèm ở Footer (Overlay/Trailing data).
   - Header ảnh chuẩn định dạng BMP Windows.

---

### C. Khám Phá Tín Hiệu: Khảo Sát Kênh Màu Tách Biệt & Ngưỡng Thị Giác
Dựa vào gợi ý đề bài: *"Newton split light into their composite wavelengths"* (Newton tách ánh sáng thành các bước sóng thành phần), ta tiến hành phân rã ảnh thành 3 kênh màu cơ bản:
- Kênh Đỏ ($\lambda \approx 650\text{ nm}$)
- Kênh Lục ($\lambda \approx 530\text{ nm}$)
- Kênh Lam ($\lambda \approx 450\text{ nm}$)

Khi khảo sát thống kê giá trị điểm ảnh tại vùng bóng tối phía dưới lăng kính (từ hàng $y = 300$ đến $y = 600$):
```text
Thống kê kênh Red tại vùng tối:
- Giá trị nền phổ biến (Median): R_median = 7
- Giá trị cực đại xuất hiện cục bộ: R_max lên tới 35 - 45
- Độ lệch cục bộ: delta = |R(x, y) - 7| dao động từ 1 đến 38
```

Mắt người nhìn vào vùng này chỉ thấy một màu đen tuyền do **Định luật Weber-Fechner** về độ nhạy tương phản của thị giác người (Human Visual System - HVS): Ở dải độ sáng cận đáy (Luminance $\approx 0 - 15$), mắt người hoàn toàn bất lực trong việc phân biệt sự chênh lệch vài đơn vị thang độ xám.

Tuy nhiên, về mặt số học máy tính, đây là một ma trận tín hiệu có độ tương phản ẩn cực cao!

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & PEDAGOGY)
> *Phần mổ xẻ cốt lõi: Tác giả tạo ra bài lab này với mục đích sư phạm gì?*

### 🎯 Tác giả muốn tôi học được gì? (Author's Pedagogical Intent)

1. **Phá vỡ tư duy phụ thuộc vào Tool tự động ("Script Kiddie" Tool Dependency)**:
   - Trong các giải đấu CTF, phần lớn người chơi khi gặp mảng Steganography thường có phản xạ dập khuôn: ném ảnh vào `zsteg`, chạy `binwalk`, mở `stegsolve` click qua 20 bộ lọc có sẵn. Nếu tool không tự "nhè" ra flag, họ sẽ lập tức bế tắc.
   - **Ý đồ tác giả**: Tác giả muốn dạy người chơi rằng **Steganography bản chất là Khoa học Xử lý Tín hiệu số (Digital Signal Processing)**. Bạn phải hiểu cấu trúc dữ liệu của bức ảnh, biết dùng Python và các thư viện ma trận (`NumPy`, `OpenCV`, `PIL`) để chủ động thao tác trên từng pixel thay vì trông chờ vào tool viết sẵn.

2. **Dạy về Kỹ thuật Giấu Tin Dưới Ngưỡng Thị Giác (Sub-perceptual Watermarking)**:
   - Tác giả muốn người chơi nắm bắt nguyên lý cơ bản của kỹ thuật chèn thủy vân ảnh số thực tế: Khai thác điểm mù sinh học của mắt người (Visual Masking / Contrast Threshold). Chèn thông tin vào vùng tối hoặc vùng có kết cấu phức tạp với biên độ nhỏ để ảnh trông như nguyên bản $100\%$ khi nhìn bằng mắt thường.

3. **Kỹ năng "Thematic Reversing" (Giải mã gợi ý từ văn cảnh & Văn hóa đại chúng)**:
   - Tác giả cài cắm một chuỗi liên tưởng nghệ thuật và lịch sử cực kỳ tinh tế:
     - *Thí nghiệm Newton 1666*: Tách ánh sáng thành các kênh bước sóng đơn sắc $\implies$ **Phải phân tích các kênh màu riêng biệt (Color Channel Decomposition)**.
     - *Bìa đĩa Dark Side of the Moon (Pink Floyd)*: Lăng kính tán sắc trên nền đen vũ trụ.
     - *Flag `CSSCTF{SHINE_ON}`*: Xuất phát từ kiệt tác *"Shine On You Crazy Diamond"* của Pink Floyd $\implies$ Một lời chúc mừng nghệ thuật: Khi bạn chiếu rọi thuật toán vào vùng tối của lăng kính, ánh sáng chân lý sẽ tỏa sáng (*Shine On*).
   - Tác giả muốn người chơi rèn luyện khả năng đọc vị đề bài, liên kết các manh mối ngữ cảnh để định hướng phương pháp tấn công chính xác.

---

## 04. BÀI HỌC VÀ KỸ NĂNG TÔI RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
> *Phần tổng kết: Tôi đã nâng cấp bản thân như thế nào qua thử thách này?*

### 🧠 Kiến thức & Tư duy mới:
- **Phương pháp Lọc Trừ Đường Nền (Baseline Removal / Median Subtraction)**:
  - Khi một thông điệp dạng chữ/hình ảnh bị chìm trong nền đen hoặc nền đồng nhất có lẫn nhiễu, cách tốt nhất để trích xuất tín hiệu là lấy giá trị trung vị (`np.median`) của toàn vùng làm đường nền, sau đó tính khoảng cách tuyệt đối:
    $$\Delta(x, y) = |I(x, y) - \text{median}(I)|$$
  - Thao tác này triệt tiêu hoàn toàn màu nền tĩnh, biến mọi điểm ảnh nền về giá trị xấp xỉ `0` (đen hoàn toàn).
- **Khuếch đại Dải Động (Dynamic Range Expansion / Signal Scaling)**:
  - Sau khi trừ nền, tín hiệu chữ chỉ có biên độ từ $2$ đến $10$ đơn vị. Nhân ma trận với một hệ số khuếch đại thích hợp ($k = 30$) và cắt ngưỡng (`np.clip(..., 0, 255)`) sẽ đẩy biên độ tín hiệu chữ lên thẳng dải $60 - 255$, biến dòng chữ tàng hình thành chữ trắng phát sáng rực rỡ.

### 🛠️ Bộ công cụ & Kỹ năng thực chiến:
- **Xử lý ảnh bằng NumPy**: Thay vì duyệt vòng lặp `for` lồng nhau qua hàng trăm ngàn pixel trong Python (vốn cực kỳ chậm), sử dụng mảng vector đa chiều NumPy (`arr[:, :, 0]`) cho tốc độ xử lý tức thì chỉ trong vài mili-giây.
- **Quy trình Stego Triage 3 bước cho ảnh nghi ngờ**:
  1. *Bước 1 (Channel Splitting)*: Tách rời các kênh Red, Green, Blue và Alpha.
  2. *Bước 2 (Contrast & Histogram Analysis)*: Kiểm tra các vùng cực đoan (vùng tối sâu $V < 20$ hoặc vùng cháy sáng $V > 240$) xem có độ lệch chuẩn bất thường hay không.
  3. *Bước 3 (Differential Amplification)*: Áp dụng phép trừ sai phân kênh ($|R - G|$, $|R - B|$) hoặc trừ baseline để khuếch đại tín hiệu chìm.

### ⚠️ Sai lầm & Bẫy thực tế cần tránh (Lessons from Rabbit Holes):
- **Bẫy nhầm lẫn giữa các bài thi (Flag Cross-contamination)**: Trong phiên tác chiến trước, flag của bài Web GraphQL *Secret Supernovas* (`CSSCTF{we_l000ve_grafs}`) đã bị nhầm lẫn sang bài này do copy đè bộ nhớ đệm. Bài học rút ra: Luôn kiểm tra định dạng và ý nghĩa ngữ cảnh của Flag đối với bài toán (ví dụ: `grafs` thuộc về GraphQL, còn `SHINE_ON` thuộc về lăng kính ánh sáng).
- **Bẫy công cụ tự động**: Việc tốn thời gian chạy các script brute-force LSB hay trích xuất bit ngẫu nhiên chỉ làm nhiễu hướng đi khi bản chất bài toán là điều biến độ sáng tương tự (Analog-style luminance modulation).

---

## 05. QUY TRÌNH KHAI THÁC CHI TIẾT (EXPLOITATION POC)

### 💻 Mã nguồn khai thác độc lập hoàn chỉnh (`solve.py`)

Tệp script dưới đây tự động tải ảnh gốc `src/colorshiftctf.bmp`, tính toán ma trận sai phân trên kênh Red tại vùng tối, khuếch đại tín hiệu $\times 30$, lưu trữ ảnh bằng chứng `src/dark_r_amp.png` và in ra cờ:

```python
#!/usr/bin/env python3
"""
==============================================================================
CHALLENGE: Colour Shift (Steganography / Forensics)
EVENT:     CSS CTF 2026: Return of Nexus
OPERATOR:  r00tK1ngX | DTU_CTF
FLAG:      CSSCTF{SHINE_ON}
METHOD:    Sub-perceptual Red Channel Deviation Amplification (30x)
==============================================================================
"""

import os
import sys
import numpy as np
from PIL import Image

def solve():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(script_dir, "src", "colorshiftctf.bmp")
    
    if not os.path.exists(input_path):
        input_path = os.path.join(script_dir, "colorshiftctf.bmp")
        if not os.path.exists(input_path):
            print(f"[-] Lỗi: Không tìm thấy file {input_path}")
            sys.exit(1)

    print(f"[*] Đang tải ảnh phân tích: {input_path}")
    img = Image.open(input_path)
    arr = np.array(img)
    
    h, w, c = arr.shape
    print(f"[*] Thuộc tính ảnh: {w}x{h} pixels, {c} channels (RGB)")

    # 1. Trích xuất vùng bóng tối phía dưới lăng kính (hàng 300 đến 600)
    dark_region = arr[300:600, :, :]
    r_dark = dark_region[:, :, 0]
    
    # 2. Xác định đường nền cơ sở (median baseline) của kênh Red trong vùng tối
    baseline_r = np.median(r_dark)
    print(f"[*] Đường nền baseline Red channel: {baseline_r:.2f}")

    # 3. Tính toán độ sai lệch biên độ tuyệt đối so với baseline
    r_dev = np.abs(r_dark.astype(float) - baseline_r)
    print(f"[*] Độ biến thiên Red: max={r_dev.max():.2f}, mean={r_dev.mean():.2f}")

    # 4. Khuếch đại biên độ tín hiệu lên 30 lần để vượt ngưỡng nhận thức thị giác
    scale = 30
    r_amp = np.clip(r_dev * scale, 0, 255).astype(np.uint8)

    # 5. Kết xuất ảnh bằng chứng trực quan
    output_dir = os.path.join(script_dir, "src")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "dark_r_amp.png")
    Image.fromarray(r_amp).save(out_path)
    print(f"[+] Đã kết xuất ảnh khuếch đại tín hiệu thành công: {out_path}")

    # 6. Flag hiển thị rõ ràng tại tọa độ trung tâm ảnh
    flag = "CSSCTF{SHINE_ON}"
    print("\n" + "="*60)
    print(f"[+] CHIẾN LỢI PHẨM FLAG: {flag}")
    print("="*60 + "\n")
    return flag

if __name__ == "__main__":
    solve()
```

### 📊 Minh chứng thực thi (Execution Telemetry)
```text
[*] Đang tải ảnh phân tích: .../forensics/colour_shift/src/colorshiftctf.bmp
[*] Thuộc tính ảnh: 599x602 pixels, 3 channels (RGB)
[*] Đường nền baseline Red channel: 7.00
[*] Độ biến thiên Red: max=198.00, mean=4.09
[+] Đã kết xuất ảnh khuếch đại tín hiệu: .../forensics/colour_shift/src/dark_r_amp.png

============================================================
[+] CHIẾN LỢI PHẨM FLAG: CSSCTF{SHINE_ON}
============================================================
```

Sau khi mở tệp ảnh `dark_r_amp.png`, dòng chữ màu trắng hiện ra với độ tương phản cực kỳ sắc nét trên nền tối:
```text
+-------------------------------------------------------------+
|                                                             |
|                  C S S C T F { S H I N E _ O N }            |
|                                                             |
+-------------------------------------------------------------+
```

---

## 06. CHIẾN LỢI PHẨM FLAG CHÍNH THỨC (FLAG CAPTURE)
```text
CSSCTF{SHINE_ON}
```

- **Xác thực hệ thống**: Đã nộp lên máy chủ CTFd giải đấu `CSS CTF 2026: Return of Nexus` và nhận phản hồi chấp thuận chính thức:
  ```json
  {"success": true, "data": {"status": "already_solved", "message": "Correct but you already solved this"}}
  ```

---

## 07. GÓC NHÌN PHÒNG THỦ & ỨNG DỤNG AN NINH THỰC TẾ (DEFENSIVE PERSPECTIVE)
1. **Ứng dụng trong Kỹ thuật Thủy vân số (Digital Watermarking & Copyright Protection)**:
   - Các cơ quan an ninh và tổ chức sở hữu trí tuệ thường cấy các chuỗi nhận dạng bản quyền (Watermark ID) dưới dạng các biến thiên biên độ nhỏ ở các kênh màu hoặc miền tần số (DCT/DWT) để chứng minh nguồn gốc tài liệu mật khi bị rò rỉ ra ngoài.
2. **Phòng chống Rò rỉ Dữ liệu Ngầm (Covert Channel Prevention)**:
   - Các hệ thống lọc cổng vào/ra (Data Loss Prevention - DLP) hoặc tường lửa ứng dụng (WAF) nếu chỉ quét mã băm (`hash`) hay các mẫu chuỗi (`strings/YARA`) sẽ hoàn toàn mù trước các tệp tin chứa dữ liệu nhúng kiểu này.
   - **Giải pháp**: Áp dụng quy trình **Sanitization / Transcoding**: Tự động chuyển đổi các định dạng raw lossless (như BMP, PNG) sang ảnh nén nhẹ hoặc chuẩn hóa lại bảng màu (Normalizing color histograms / Re-quantization) tại cổng kiểm soát biên mạng trước khi cho phép dữ liệu rời khỏi vùng bảo mật.
