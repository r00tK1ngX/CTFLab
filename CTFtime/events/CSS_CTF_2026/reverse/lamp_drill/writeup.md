---
title: "lamp_drill"
ctf_event: "CSS_CTF_2026"
category: "reverse"
difficulty: "Easy"
points: 49
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{css}"
tags: [reverse, hardware, logic_gates, truth_table, svg_analysis]
---

# 🚩 [WRITEUP] LAMP_DRILL (HARDWARE: REVERSE)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Bài thi mô phỏng một bài toán đảo ngược phần cứng cơ bản biểu diễn bằng hình ảnh/vector SVG (`lampDrill.svg` và `lampDrill.png`). Bằng cách bóc tách bảng chân trị của các bóng đèn ở phần tiêu đề, ta nhận diện được cổng logic AND 2 ngõ vào. Áp dụng cổng AND cho 3 hàng gồm 8 cặp đèn ngõ vào bên dưới, ta trích xuất được 3 byte mã ASCII nhị phân ghép thành chuỗi `css`, từ đó hoàn thành cờ chuẩn giải đấu `CSSCTF{css}`.

- **Mục tiêu**: Phân tích sơ đồ mạch logic đèn để khôi phục chuỗi bit mã hóa bản rõ.
- **Lỗ hổng / Kỹ thuật chính**: Phân tích mạch điện tử số (Digital Logic Analysis), ánh xạ bảng chân trị cổng AND, và bóc tách tọa độ vector SVG tự động.
- **Điểm số**: 49 PTS.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu (File & Artifact Triage)
Đề bài cung cấp 2 tệp tin hình ảnh trực quan:
- `lampDrill.png`: Tệp ảnh đồ họa 2624 x 1472 RGBA.
- `lampDrill.svg`: Tệp đồ họa vector sinh bởi thư viện Matplotlib v3.9.2.

Gợi ý & Mô tả đề bài:
- Mô tả: *"Warm-up. No spaces."*
- Hint 1: *"These artists may help"* (chi phí 5 điểm).
- Hint 2: *"Logical"* (chi phí 15 điểm).

### B. Mổ Xẻ Quy Tắc Cổng Logic & Tọa Độ Hình Học
Mở tệp `lampDrill.svg`, ta trích xuất được 60 hình tròn (đường kính $23.0 \times 23.0$ pt) phân bổ trên 4 trục tọa độ $Y$:
1. **Dòng quy tắc ($Y \approx 170$)**: Gồm 4 cặp ngõ vào $\rightarrow$ ngõ ra:
   - `● ● -> ●` ($1 \land 1 = 1$)
   - `● ○ -> ○` ($1 \land 0 = 0$)
   - `○ ● -> ○` ($0 \land 1 = 0$)
   - `○ ○ -> ○` ($0 \land 0 = 0$)
   Trong đó:
   - `●` (màu tô `#1c1915`): Đại diện cho mức logic cao (`HIGH` / `1`).
   - `○` (màu tô `#f7f4ee`): Đại diện cho mức logic thấp (`LOW` / `0`).
   $\Longrightarrow$ Đây chính là cổng logic **`AND`** thuần túy.

2. **Các hàng dữ liệu bên dưới ($Y \approx 270, 374, 478$)**:
   Mỗi hàng chứa đúng 8 hộp chữ nhật nối tiếp nhau bằng mũi tên. Mỗi hộp chứa 2 bóng đèn ngõ vào $(A, B)$ đi qua cổng AND để sinh ra 1 bit ngõ ra $Q = A \land B$. Như vậy mỗi hàng biểu diễn đúng **8 bits = 1 Byte ASCII**.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu sâu sắc người ra đề nghĩ gì khi thiết kế bài toán này và họ muốn dạy ta bài học gì.*

### 🎯 1. Tác Giả Muốn Tôi Học Được Gì? (Intended Pedagogical Goal)
- **Tư duy Phần cứng Số (Digital Hardware Reversing)**: Mọi hệ thống máy tính hay vi mạch nhúng đều bắt đầu từ các cổng logic cơ bản (`AND`, `OR`, `NOT`, `XOR`). Tác giả muốn người chơi mới bắt đầu không sợ hãi mảng Hardware, mà nhìn nhận mạch điện tử như các phép toán logic đơn giản.
- **Biểu diễn Dữ liệu theo Khối (Bitstream Endianness & Framing)**: Mỗi khối 8 cặp đèn tương ứng với một khung byte (frame) đi từ trái sang phải (MSB đến LSB).
- **Kỹ năng liên kết manh mối văn hóa đại chúng (Pop-Culture Clue Correlation)**: Gợi ý *"These artists may help"* hướng người chơi đến ban nhạc indie-rock **CSS** (*Cansei de Ser Sexy*). Tác giả muốn kiểm tra khả năng liên kết giữa kết quả kỹ thuật thu được (`css`) và ngữ cảnh đề bài để tự tin nộp cờ mà không ngần ngại.

### 🕳️ 2. Bẫy Tâm Lý & Rabbit Holes (Tác Giả Đã Gài Bẫy Ta Ở Đâu?)
- **Bẫy 1: Tên bài "Lamp Drill"**: Người chơi dễ liên tưởng tới thiết bị khoan đèn, tín hiệu nhấp nháy Morse, hoặc các mạch điều khiển động cơ phức tạp thay vì nhận ra "Drill" ở đây mang nghĩa là "bài tập rèn luyện" (exercise/drill) về bóng đèn logic.
- **Bẫy 2: Chiều đọc bit (Endianness)**: Nếu đọc bit từ phải sang trái (LSB trước), giá trị byte sẽ bị đảo ngược và không thể tạo ra các ký tự ASCII có nghĩa.
- **Bẫy 3: Format cờ**: Dòng mô tả *"Warm-up. No spaces."* khiến nhiều người băn khoăn liệu cờ có phải là tên đầy đủ của ban nhạc `"CanseideSerSexy"` hay không. Tuy nhiên theo quy chuẩn giải đấu, chỉ cần bọc chuỗi 3 ký tự vào `CSSCTF{css}`.

### ⚡ 3. Intended Solve vs Unintended Solve
- **Intended Solve**: Nhìn bảng chân trị nhận diện cổng AND, tính nhẩm hoặc viết script bóc tách 3 hàng bit nhị phân, thu về 3 ký tự `c`, `s`, `s` và ghép cờ `CSSCTF{css}`.
- **Unintended Solve**: Tự động hóa hoàn toàn bằng script Python đọc XML SVG, lọc fill color theo mã màu hex và in cờ mà không cần mở file ảnh.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Khảo Sát Bảng Chân Trị Cổng Logic
Nhận diện bảng chân trị ở hàng $Y = 170$:
$$Q = A \land B$$

### Bước 2: Bóc Tách 3 Hàng Dữ Liệu
- **Hàng 1 ($Y = 270$)**:
  `[1,0], [1,1], [1,1], [0,1], [0,0], [1,0], [1,1], [1,1]`
  $\implies 01100011_2 = 0x63 \implies \text{'c'}$
- **Hàng 2 ($Y = 374$)**:
  `[0,1], [1,1], [1,1], [1,1], [1,0], [0,1], [1,1], [1,1]`
  $\implies 01110011_2 = 0x73 \implies \text{'s'}$
- **Hàng 3 ($Y = 478$)**:
  `[0,0], [1,1], [1,1], [1,1], [1,0], [0,1], [1,1], [1,1]`
  $\implies 01110011_2 = 0x73 \implies \text{'s'}$

### Bước 3: Ghép Cờ Hoàn Chỉnh
$$\text{Flag} = \text{CSSCTF\{css\}}$$

### 💻 PoC / Exploit Script Hoàn Chỉnh (`solve.py`)
```python
#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import re, os

SVG_PATH = os.path.join(os.path.dirname(__file__), "src", "lampDrill.svg")

def solve():
    tree = ET.parse(SVG_PATH)
    root = tree.getroot()

    circles = []
    for p in root.iter('{http://www.w3.org/2000/svg}path'):
        d = p.get('d', '').replace('\n', ' ')
        style = p.get('style', '')
        coords = [float(c) for c in re.findall(r'[-+]?\d*\.\d+|\d+', d)]
        if coords:
            w = max(coords[0::2]) - min(coords[0::2])
            h = max(coords[1::2]) - min(coords[1::2])
            if abs(w - 23.0) < 1.0 and abs(h - 23.0) < 1.0:
                val = 1 if '#1c1915' in style else 0
                circles.append(((min(coords[1::2]) + max(coords[1::2])) / 2,
                                (min(coords[0::2]) + max(coords[0::2])) / 2, val))

    circles.sort()
    rows = {}
    for cy, cx, val in circles:
        ry = round(cy)
        for k in rows:
            if abs(k - ry) < 10:
                rows[k].append((cx, val))
                break
        else:
            rows[ry] = [(cx, val)]

    chars = []
    for ry in sorted(rows.keys())[1:]:
        rc = sorted(rows[ry])
        bits = [rc[2*b][1] & rc[2*b+1][1] for b in range(8)]
        chars.append(chr(int("".join(map(str, bits)), 2)))

    flag = f"CSSCTF{{{''.join(chars)}}}"
    print(f"[+] Flag: {flag}")
    return flag

if __name__ == "__main__":
    solve()
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
CSSCTF{css}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

### 🧠 1. Tôi Học Được Gì? (Personal Learning Takeaways)
1. **Kỹ thuật trích xuất dữ liệu tự động từ SVG**: Khi gặp ảnh vector, việc đọc trực tiếp mã nguồn XML giúp lấy dữ liệu với độ chính xác tuyệt đối, tránh sai sót so với việc nhìn bằng mắt thường.
2. **Nguyên lý thiết kế bảng chân trị**: Nắm vững cách các cổng logic căn bản ánh xạ từ hai ngõ vào thành một ngõ ra nhị phân.
3. **Ý nghĩa của các bài Warm-up**: Đề thi khởi động thường dùng để giới thiệu format cờ của giải đấu (`CSSCTF{...}`) và tạo đà tâm lý tự tin cho các thử thách khó hơn phía sau.

### 🛠️ 2. Công Cụ & Script Cải Tiến
- Sử dụng module `xml.etree.ElementTree` của thư viện chuẩn Python để giải phẫu cấu trúc hình học SVG nhanh chóng.

### ⚠️ 3. Sai Lầm & Thời Gian Lãng Phí Cần Tránh
- Không nên phức tạp hóa bài toán ở các bài phân loại Warm-up/Beginner. Khi thấy bảng chân trị logic rõ ràng, hãy giải quyết ngay thay vì đi tìm kiếm steganography hay LSB embedding trong file ảnh PNG.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

### 🛡️ 1. Cách Vá Lỗi Triệt Để
- Trong thiết kế vi mạch nhúng, các chân đèn LED chỉ báo trạng thái hoặc các đường bus lộ thiên không được phản ánh trực tiếp giá trị logic của các thanh ghi nhạy cảm để tránh rò rỉ kênh kề quang học (Optical Side-Channel Leakage).
- Áp dụng kỹ thuật xáo trộn dữ liệu (Data Bus Scrambling) để trạng thái logic trên đường truyền luôn có entropy cao.
