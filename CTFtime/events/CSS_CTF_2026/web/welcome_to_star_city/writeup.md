---
title: "welcome_to_star_city"
ctf_event: "CSS_CTF_2026"
category: "web"
difficulty: "Easy"
points: 50
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{we_BU1LT_this_city_from_r0ck_and_R011}"
tags: [web, reconnaissance, css_comments, base64, url_decoding, source_disclosure]
---

# 🚩 [WRITEUP] Welcome to Star City (WEB - 50 PTS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt cốt lõi**: Bài thi Web trinh sát mở màn (Sanity/Warm-up) đưa người chơi đến trang cổng thông tin tĩnh của thành phố Star City. Bằng kỹ thuật phân tích mã nguồn client-side tài nguyên tĩnh (**Static Asset Reconnaissance**) trên tệp bảng định kiểu `style.css`, ta phát hiện một chuỗi chú thích độc hại bị nhà phát triển bỏ quên ở cuối tệp. Giải mã chuỗi lồng ghép **Base64 kết hợp URL-encoding** bóc tách thành công cờ chiến lợi phẩm.
- **Mục tiêu tác chiến**: Tìm kiếm thông điệp bí mật ẩn giấu trong trang web `http://34.116.80.78:9981/`.
- **Lỗ hổng cốt lõi**: Bỏ quên dữ liệu nhạy cảm và ghi chú phát triển (Sensitive Developer Comments in Production Assets) trên tệp CSS công khai.
- **Chiến lợi phẩm**: `CSSCTF{we_BU1LT_this_city_from_r0ck_and_R011}`

---

## 02. TRINH SÁT & MỔ XẺ TÀI NGUYÊN (RECON & ASSET ANALYSIS)

### A. Triage Ban Đầu
- Endpoint: `http://34.116.80.78:9981/`
- Kiểm tra mã nguồn HTML `index.html`: Giao diện chào mừng thành phố với hình ảnh các vì sao và liên kết tới stylesheet:
  ```html
  <link rel="stylesheet" href="style.css">
  ```

### B. Bóc Tách `style.css`
- Tải tệp CSS về và duyệt xuống các dòng cuối cùng:
  ```css
  /*Q1NTQ1RGJTdCd2VfQlUxTFRfdGhpc19jaXR5X2Zyb21fcjBja19hbmRfUjAxMSU3RA*/
  ```
- Chuỗi chú thích có định dạng Base64 đặc trưng (ký tự `A-Za-z0-9+/`).

---

## 03. TƯ DUY TÁC GIẢ & Ý ĐỒ THIẾT KẾ LAB (AUTHOR MINDSET)

- 🎯 **Tác giả muốn người chơi học được gì? (Author's Pedagogical Goal)**:
  1. **Thói quen trinh sát toàn diện (Exhaustive Client-side Enumeration)**: Không bao giờ chỉ dừng lại ở việc xem `index.html`. Trong mọi cuộc kiểm thử an ninh web, các tệp tài nguyên bổ trợ như `.css`, `.js`, `.map`, `robots.txt`, `security.txt` đều phải được crawl và phân tích tự động.
  2. **Nhận diện kỹ thuật Obfuscation đa lớp cơ bản**: Dữ liệu thường được che giấu qua nhiều tầng biến đổi (Base64 $\to$ URL Encoding $\to$ Cleartext).
  3. **Văn hóa bảo mật chuỗi cung ứng mã nguồn**: Nhắc nhở các lập trình viên rằng client-side code là hoàn toàn công khai; minification và bundler không phải là giải pháp bảo mật.

- 🕳️ **Bẫy tâm lý (The Rabbit Hole)**:
  - Một số người chơi quá tập trung vào tìm kiếm lỗ hổng Server-Side (SQLi, SSTI, Command Injection) trên form mà bỏ qua bước trinh sát căn bản nhất của một Web Pentester: "Luôn đọc kỹ toàn bộ Static Assets".

---

## 04. QUY TRÌNH GIẢI MÃ CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Trích Xuất Payload
Chuỗi Base64: `Q1NTQ1RGJTdCd2VfQlUxTFRfdGhpc19jaXR5X2Zyb21fcjBja19hbmRfUjAxMSU3RA==`

### Bước 2: Giải Mã Base64 & URL Decode
1. Giải mã Base64:
   $$\text{Base64Decode}(\text{"Q1NTQ1RG..."}) = \text{"CSSCTF\%7Bwe\_BU1LT\_this\_city\_from\_r0ck\_and\_R011\%7D"}$$
2. Giải mã URL Encoding:
   $$\text{URLDecode}(\text{"\%7B"} \to \text{"\{"}, \text{"\%7D"} \to \text{"\}"}) = \text{"CSSCTF\{we\_BU1LT\_this\_city\_from\_r0ck\_and\_R011\}"}$$

### 💻 PoC / Exploit Script Hoàn Chỉnh (`solve.py`)
```python
import re
import base64
import urllib.parse
import requests

TARGET_URL = "http://34.116.80.78:9981"

def solve():
    r = requests.get(f"{TARGET_URL}/style.css", timeout=10)
    match = re.search(r'/\*([A-Za-z0-9+/=]+)\*/', r.text)
    if not match:
        raise ValueError("[-] Không tìm thấy chú thích Base64 trong style.css!")
        
    b64_payload = match.group(1)
    b64_payload += '=' * (-len(b64_payload) % 4)
    raw_flag = base64.b64decode(b64_payload).decode()
    flag = urllib.parse.unquote(raw_flag)
    print(f"[+] Flag captured: {flag}")
    return flag

if __name__ == "__main__":
    solve()
```

---

## 05. CHIẾN LỢI PHẨM (FLAG CAPTURE)
```text
CSSCTF{we_BU1LT_this_city_from_r0ck_and_R011}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật thu nạp**: Tự động hóa crawl và trích xuất regex trên các tệp static assets.
- 🛠️ **Công cụ khuyên dùng**: `ffuf`, `katana`, `LinkFinder`, `SecretFinder`.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Quy trình Build CI/CD sạch**: Thiết lập các plugin minifier (như Terser, Clean-CSS, PostCSS) với cờ `discardComments: true` để tự động loại bỏ 100% chú thích của lập trình viên trước khi đẩy lên CDN/Production.
- 🔒 **Chính sách rà soát bảo mật mã nguồn (Pre-commit Linter)**: Dùng Git hooks quét các mẫu mã nhạy cảm hoặc cờ thử nghiệm trước khi merge vào nhánh chính.
