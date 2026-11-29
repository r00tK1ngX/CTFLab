---
title: "chrono_ii"
ctf_event: "CSS_CTF_2026"
category: "crypto"
difficulty: "Intermediate"
points: 300
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{th3_cl0ck_r3m3mb3rs_3very_s3c0nd}"
tags: [crypto, stream_cipher, known_plaintext_attack, gear_cipher, modular_arithmetic]
---

# 🚩 [WRITEUP] CHRONO_II (CRYPTO)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Bài thi triển khai một hệ mật mã luồng bánh răng đồng hồ động (Dynamic Clockwork Gear Cipher) phát trực tiếp qua giao thức HTTP với chu kỳ 1 Hz. Bằng kỹ thuật phân tích tương quan trễ thời gian (Time-Lag Cross-Correlation) dựa trên mỏ neo bản rõ đã biết (Known Plaintext Attack) từ tiền tố `CSSCTF`, ta khôi phục trọn vẹn mô hình hai bánh răng nguyên tố cùng nhau kích thước 7 và 11 (chu kỳ $P = 77$) và bước nhảy không gian $34$ giây/ký tự, từ đó giải mã bản tin và chiếm đoạt Flag 300 điểm.

- **Mục tiêu**: Bẻ khóa bản tin mã hóa thay đổi liên tục theo thời gian thực tại endpoint `http://34.116.80.78:8001/api/feed`.
- **Lỗ hổng cốt lõi**: Khóa biến thiên theo chu kỳ hữu hạn thấp ($77$ trạng thái) và suy biến từ chuyển động cơ học tuần hoàn tuyến tính, cho phép khôi phục toàn bộ không gian khóa chỉ với 60 giây quan sát tiền tố đã biết `CSSCTF`.
- **Điểm số**: 300 PTS (Chưa có đội nào giải được tại thời điểm khai thác - First Blood).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu (File & Checksec / Endpoint Scan)
Target là một dịch vụ web HTTP độc lập tại cổng 8001:
```bash
curl -s -i "http://34.116.80.78:8001"
# Header phản hồi: Server: nginx, Cache-Control: no-store
# Phân tích giao diện: Animated Clock SVG, telemetry 1 Hz, nút tải capture.json
```

Dịch vụ cung cấp 2 nguồn dữ liệu:
1. `/capture.json`: Tệp tin JSON lưu 60 bản ghi liên tiếp trong 60 giây gần nhất.
2. `/api/feed`: API cấp phát trực tiếp mảng các bản ghi mã hóa theo thời gian thực (UTC).

Mỗi bản ghi có cấu trúc:
```json
{
  "timestamp": "2026-09-30T06:56:19Z",
  "ciphertext": "GYVSCK{bn6_ca7fn_a3p9vl3za_4gqyb_b3k8yi}"
}
```

### B. Mổ Xẻ Điểm Gãy Mã Nguồn & Cơ Chế Lỗi (Root Cause)
1. **Bảo toàn định dạng phân mảnh (Format Preservation)**:
   Qua 60 bản ghi, các ký tự đặc biệt `{`, `}`, `_` luôn xuất hiện cố định tại các vị trí:
   - Index `6`: `{`
   - Index `10`: `_`
   - Index `16`: `_`
   - Index `26`: `_`
   - Index `32`: `_`
   - Index `39`: `}`
   Điều này chứng minh các dấu phân tách cấu trúc không bị mã hóa và không tiêu thụ bước nhảy khóa $ki$.

2. **Tính chất phân vùng ký tự**:
   - Vị trí `0..5`: Luôn là chữ cái in hoa `[A-Z]`.
   - Vị trí `7..38`: Các vị trí chữ cái luôn là chữ thường `[a-z]`, các vị trí chữ số luôn là chữ số `[0-9]`. Không bao giờ có sự nhảy lẫn giữa chữ và số.
   - Cơ chế dịch chuyển áp dụng riêng biệt:
     $$C_{upper} = (P + K) \pmod{26}$$
     $$C_{lower} = (P + K) \pmod{26}$$
     $$C_{digit} = (P + K) \pmod{10}$$

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu sâu sắc người ra đề nghĩ gì khi thiết kế bài toán này và họ muốn dạy ta bài học gì.*

### 🎯 1. Tác Giả Muốn Tôi Học Được Gì? (Intended Pedagogical Goal)
- **Mô phỏng cơ chế mật mã cơ học (Mechanical Cryptography)**: Tác giả muốn người chơi hiểu cách một cỗ máy vật lý (như đồng hồ, Enigma, hay Lorenz cipher) hoạt động dưới góc nhìn toán học. Các bánh răng cơ khí khi quay sẽ tạo ra các chu kỳ tuần hoàn dựa trên số răng của chúng.
- **Tư duy Bánh răng Nguyên tố cùng nhau (Coprime Gears)**: Câu trích dẫn để lại trong mechanism:
  > *“Gears are beautiful. A few turning together can tell the time.”*
  Tác giả cố tình gợi ý về hai bánh răng quay lồng nhau. Để tạo ra chu kỳ dài nhất từ các bánh răng nhỏ, người kỹ sư đồng hồ chọn các số nguyên tố cùng nhau: $7$ và $11$. Chu kỳ quay toàn cục chính là bội chung nhỏ nhất:
  $$P = \operatorname{lcm}(7, 11) = 7 \times 11 = 77\ \text{giây}$$
- **Bước nhảy không - thời gian 2 chiều (Spatio-Temporal Delay Line)**: Khóa không chỉ trôi theo thời gian $t$ mà còn trượt dọc theo chiều dài văn bản $ki$. Mỗi ký tự tiếp theo bị trễ đúng **34 giây** so với ký tự trước:
  $$u = (t - 34 \times ki) \pmod{77}$$
- **Sức mạnh của Known Plaintext Attack (KPA)**: Trong thực tế, việc chuẩn hóa format gói tin (`CSSCTF{...}`) chính là tử huyệt. Tác giả muốn người chơi nhận thức rằng chỉ cần biết trước 6 byte đầu, toàn bộ trạng thái $77$ pha của bộ sinh khóa sẽ bị lột trần hoàn toàn mà không cần biết thuật toán nội tại của generator.

### 🕳️ 2. Bẫy Tâm Lý & Rabbit Holes (Tác Giả Đã Gài Bẫy Ta Ở Đâu?)
- **Bẫy 1: Đồng hồ 12 giờ / 60 giây**: Giao diện hiển thị một chiếc đồng hồ kim chuyển động mượt mà với 12 giờ và 60 giây. Rất nhiều người chơi sẽ bị đánh lừa đi tìm chu kỳ liên quan đến 60 (giây), 3600 (giờ), 86400 (ngày) hoặc các mốc thời gian Gregorian như ở Chrono I. Nhưng thực tế cỗ máy bên trong lại chạy theo chu kỳ 77 giây (hoàn toàn phi tiêu chuẩn đối với đồng hồ dân dụng)!
- **Bẫy 2: Tưởng là PRNG mật mã hiện đại**: Khi thấy ciphertext thay đổi từng giây với các chữ số và chữ cái ngẫu nhiên, người chơi dễ nghĩ đến việc reverse hash (MD5/SHA), tìm seed của `random.seed(timestamp)` hoặc crack LCG 64-bit.
- **Bẫy 3: Bẫy lệch pha vị trí ký tự (Index vs Key Index)**: Nếu người chơi dùng chỉ số mảng tuyệt đối $pos$ (từ 0 đến 39) để tính $u = (t - 34 \times pos) \pmod{77}$, các ký tự sau dấu `{` và `_` sẽ bị lệch pha hoàn toàn và giải mã ra chuỗi vô nghĩa. Chỉ khi nhận ra $ki$ chỉ tăng khi gặp ký tự alphanumeric, bản rõ mới xuất hiện.
- **Bẫy 4: Bẫy bảng mã Base36**: Nhìn thấy cả chữ và số, phản xạ ban đầu là dùng bảng ký tự `a-z0-9` (36 ký tự) xoay vòng `mod 36`. Nhưng tác giả tách riêng chữ xoay `mod 26` và số xoay `mod 10`.

### ⚡ 3. Intended Solve vs Unintended Solve
- **Intended Solve**: Lấy 60 bản ghi, tính độ dời tại 6 ký tự đầu `CSSCTF`, chạy phân tích tương quan chéo (cross-correlation) để tìm độ trễ 34 và chu kỳ 77, lấp đầy bảng tra cứu 77 trạng thái $F(u)$, sau đó giải mã bất kỳ dòng ciphertext nào. Đây chính là con đường toán học chuẩn xác 100% mà tác giả thiết kế.
- **Unintended Solve**: Không có đường tắt vì khóa biến thiên liên tục mỗi giây và không có lỗ hổng rò rỉ mã nguồn phía server.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Thu Thập Telemetry Dòng Khóa (60 Giây Capture)
Tải `capture.json` hoặc gọi trực tiếp `/api/feed`:
```bash
curl -s "http://34.116.80.78:8001/capture.json" -o capture.json
```

### Bước 2: Tấn Công Bản Rõ Đã Biết (Known Plaintext Analysis)
Với mỗi bản ghi ở giây $t$, tiền tố 6 ký tự luôn là `CSSCTF`:
$$s_i(t) = (C_i(t) - P_i) \pmod{26} \quad \text{với } P = [\text{'C'}, \text{'S'}, \text{'S'}, \text{'C'}, \text{'T'}, \text{'F'}]$$

### Bước 3: Xác Định Chu Kỳ & Độ Trễ Không - Thời Gian
Chạy tương quan chéo giữa các cột độ dời:
- $\text{lag}(pos\ 0, pos\ 2) = -9 \implies K(2, t) = K(0, t + 9)$
- $\text{lag}(pos\ 0, pos\ 4) = -18 \implies K(4, t) = K(0, t + 18)$
- $\text{lag}(pos\ 0, pos\ 1) = 34 \implies K(1, t) = K(0, t - 34)$

Giải hệ đồng dư:
$$2 \times 34 = 68 \equiv -9 \pmod P \implies 68 + 9 = 77 = P$$
$$3 \times 34 = 102 \equiv 25 \pmod{77}$$
Chu kỳ $P = 77$. Với mỗi ký tự thứ $ki$ tại thời điểm $t$, trạng thái bánh răng là:
$$u = (t - 34 \times ki) \pmod{77}$$

### Bước 4: Tái Cấu Trúc Toàn Bộ Bảng Trạng Thái $F(u)$
Với 60 bản ghi, mỗi giây cung cấp 6 điểm mẫu trên vòng tròn 77 trạng thái:
$$60 \times 6 = 360\ \text{mẫu} \gg 77\ \text{trạng thái}$$
Thu được đầy đủ 77/77 giá trị của hàm xoay bánh răng $F(u)$ với 0 xung đột!

### Bước 5: Giải Mã Hoàn Chỉnh (Decryption Routine)
Duyệt qua từng ký tự của ciphertext:
- Bỏ qua ký tự định dạng `{`, `}`, `_` (giữ nguyên).
- Với ký tự alphanumeric, tính $u = (t - 34 \times ki) \pmod{77}$ và $K = F(u)$:
  - Chữ in hoa: $P = (C - 'A' - K) \pmod{26} + 'A'$
  - Chữ in thường: $P = (C - 'a' - K) \pmod{26} + 'a'$
  - Chữ số: $P = (D - K) \pmod{10}$
  - Tăng $ki \leftarrow ki + 1$.

### 💻 PoC / Exploit Script Hoàn Chỉnh (`solve.py`)
```python
#!/usr/bin/env python3
import json, urllib.request, os
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
SRC_CAPTURE = os.path.join(BASE_DIR, "src", "capture.json")
LIVE_ENDPOINT = "http://34.116.80.78:8001/api/feed"

PREFIX = "CSSCTF"
PERIOD = 77
STRIDE = 34

def solve():
    if os.path.exists(SRC_CAPTURE):
        with open(SRC_CAPTURE, "r") as f:
            data = json.load(f)
    else:
        req = urllib.request.Request(LIVE_ENDPOINT, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())

    # 1. Khôi phục bảng trạng thái 77 bánh răng F(u)
    f_map = {}
    for r in data:
        epoch = int(datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).timestamp())
        for pos in range(len(PREFIX)):
            u = (epoch - STRIDE * pos) % PERIOD
            shift = (ord(r["ciphertext"][pos]) - ord(PREFIX[pos])) % 26
            f_map[u] = shift

    assert len(f_map) == PERIOD, f"Chưa đủ 77 trạng thái! Hiện có: {len(f_map)}"

    # 2. Giải mã bản ghi mẫu
    sample = data[0]
    epoch = int(datetime.fromisoformat(sample["timestamp"].replace("Z", "+00:00")).timestamp())
    ct = sample["ciphertext"]

    pt = []
    ki = 0
    for c in ct:
        if c in "{}_":
            pt.append(c)
        else:
            u = (epoch - STRIDE * ki) % PERIOD
            k = f_map[u]
            if c.isupper():
                pt.append(chr((ord(c) - ord("A") - k) % 26 + ord("A")))
            elif c.islower():
                pt.append(chr((ord(c) - ord("a") - k) % 26 + ord("a")))
            elif c.isdigit():
                pt.append(str((int(c) - k) % 10))
            ki += 1

    flag = "".join(pt)
    print(f"[+] Flag giải mã thành công: {flag}")
    return flag

if __name__ == "__main__":
    solve()
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
CSSCTF{th3_cl0ck_r3m3mb3rs_3very_s3c0nd}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

### 🧠 1. Tôi Học Được Gì? (Personal Learning Takeaways)
1. **Phương pháp phân tích tín hiệu tương quan trễ (Cross-Correlation for Cryptanalysis)**: Khi gặp một hệ mật mã biến thiên theo thời gian thực (real-time streaming), việc tính lag giữa các vị trí ký tự là chìa khóa vàng để lột trần mối liên hệ không - thời gian giữa các luồng khóa.
2. **Nguyên lý bánh răng đồng dư (Modular Gears & LCM Periodicity)**: Hiểu cách các hệ cơ khí cổ điển tạo ra chu kỳ lớn bằng các bánh răng nhỏ nguyên tố cùng nhau ($\gcd(7, 11) = 1 \implies P = 77$).
3. **Phân biệt rạch ròi giữa Index vật lý ($pos$) và Index logic ($ki$)**: Trong mật mã học cổ điển, các ký tự không thuộc bảng chữ cái (như dấu gạch dưới, dấu ngoặc) thường là trong suốt (transparent) và không làm tiêu hao trạng thái nội tại của cỗ máy mã hóa.
4. **Kỹ thuật tấn công bảo toàn định dạng đa bảng (Multialphabet FPE Reversal)**: Tách rời phân tích cho chữ in hoa (`mod 26`), chữ in thường (`mod 26`) và chữ số (`mod 10`).

### 🛠️ 2. Công Cụ & Script Cải Tiến
- Xây dựng framework tự động kết hợp phân tích tĩnh (từ tệp dump `capture.json`) và động (kéo live stream qua HTTP API).
- Tự động hóa việc giải hệ phương trình đồng dư tìm chu kỳ $P$ mà không cần đoán mò.

### ⚠️ 3. Sai Lầm & Thời Gian Lãng Phí Cần Tránh
- Không được để giao diện người dùng (đồng hồ 12 giờ / 60 giây) đánh lạc hướng tư duy toán học thuần túy. Luôn tin vào số liệu thống kê từ bản mã (ciphertext analytics) hơn là hình ảnh trực quan mà tác giả dựng lên.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

### 🛡️ 1. Cách Vá Lỗi Triệt Để
- **Loại bỏ mật mã cơ học tự chế (Don't Roll Your Own Crypto)**: Các thuật toán dịch chuyển tuyến tính hoặc PRNG chu kỳ ngắn tuyệt đối không được sử dụng để bảo vệ thông tin mật.
- **Chuyển dịch sang mật mã hiện đại có xác thực (AEAD)**:
  Sử dụng chuẩn mã hóa tiêu chuẩn công nghiệp như **AES-256-GCM** hoặc **ChaCha20-Poly1305** với Nonce ngẫu nhiên 96-bit duy nhất cho mỗi bản tin:
  ```python
  from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
  import os

  key = ChaCha20Poly1305.generate_key()
  chacha = ChaCha20Poly1305(key)
  nonce = os.urandom(12)
  ciphertext = chacha.encrypt(nonce, plaintext.encode(), associated_data=None)
  ```

### 🔒 2. Phòng Thủ Nhiều Lớp (Defense-in-Depth)
- **Chống rò rỉ siêu dữ liệu (Metadata Hiding)**: Không giữ nguyên các ký tự cấu trúc như `_` hay `{}` ở dạng bản rõ. Mã hóa toàn bộ gói tin thành chuỗi nhị phân ngẫu nhiên (opaque binary payload / base64).
- **Rate-limiting & Token Auth**: Giới hạn tần suất gọi API `/api/feed` và yêu cầu xác thực phiên để ngăn chặn kẻ tấn công thu thập lượng lớn mẫu dữ liệu phục vụ phân tích tương quan chéo.
