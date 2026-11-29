---
title: "chrono_i"
ctf_event: "CSS_CTF_2026"
category: "crypto"
difficulty: "Beginner"
points: 69
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{every_second_hides_a_secret}"
tags: [crypto, vigenere, timestamp_cipher, kpa, stream_cipher]
---

# 🚩 [WRITEUP] Chrono I (CRYPTOGRAPHY - 69 PTS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt cốt lõi**: Bài thi mật mã mở màn cho chuỗi thử thách thời gian "Return of Nexus". Hệ thống phát ra một bức điện mã hóa `ESUITO{gwfvb_xejqnf_nimgt_b_whhrlv}` kèm theo chỉ dấu thời gian phát sóng `2026/09/21 14:35:07` và gợi ý triết lý *"The time is always the key to unlock it"*. Bằng kỹ thuật phân tích tấn công bản rõ đã biết (**Known Plaintext Attack - KPA**) trên tiền tố `CSSCTF{`, ta nhanh chóng chứng minh thuật toán mã hóa là biến thể **Vigenère Digit-Shift Stream Cipher**, trong đó chuỗi chữ số của timestamp được dùng tuần hoàn làm bước nhảy (shift offset).
- **Mục tiêu tác chiến**: Giải mã ciphertext và trích xuất cờ ẩn giấu trong bức điện.
- **Lỗ hổng cốt lõi**: Không gian khóa suy thoái hoàn toàn về dữ liệu công khai (Public Metadata Leakage - timestamp hiển thị trên bản tin).
- **Chiến lợi phẩm**: `CSSCTF{every_second_hides_a_secret}`

---

## 02. TRINH SÁT & PHÂN TÍCH MẬT MÃ (CRYPTANALYSIS & RECON)

### A. Triage Dữ Liệu Ban Đầu
- Thông điệp đề bài:
  ```text
  2026/09/21 14:35:07 - "As always, The time is always the key to unlock it"
  Ciphertext: ESUITO{gwfvb_xejqnf_nimgt_b_whhrlv}
  ```

### B. Đối Chiếu KPA (Known Plaintext Attack)
- Ta biết định dạng cờ của cuộc thi là `CSSCTF{...}`.
- So sánh các ký tự tương ứng:
  | Vị trí | Bản mã ($C$) | Bản rõ ($P$) | Độ lệch ($C - P \pmod{26}$) | Ký tự Timestamp |
  | :---: | :---: | :---: | :---: | :---: |
  | 0 | `E` (4) | `C` (2) | **2** | `'2'` |
  | 1 | `S` (18) | `S` (18) | **0** | `'0'` |
  | 2 | `U` (20) | `S` (18) | **2** | `'2'` |
  | 3 | `I` (8) | `C` (2) | **6** | `'6'` |
  | 4 | `T` (19) | `T` (19) | **0** | `'0'` |
  | 5 | `O` (14) | `F` (5) | **9** | `'9'` |
- Khóa dịch chuyển chính là chuỗi số: `20260921143507`.
- Các ký tự đặc biệt (`{`, `_`, `}`) giữ nguyên và không làm tăng chỉ số khóa.

---

## 03. TƯ DUY TÁC GIẢ & Ý ĐỒ THIẾT KẾ LAB (AUTHOR MINDSET)

- 🎯 **Tác giả muốn người chơi học được gì? (Author's Pedagogical Goal)**:
  1. **Khái niệm Stream Cipher cơ bản & State Derivation**: Giới thiệu cho người chơi cách một luồng khóa (Keystream) được gắn với trạng thái thời gian (Time-based keystream).
  2. **Tầm quan trọng của KPA**: Nhấn mạnh rằng khi biết cấu trúc cờ chuẩn, bất kỳ thuật toán hoán vị/dịch chuyển tuyến tính nào cũng bị bẻ gãy ngay lập tức ở những bytes đầu tiên.
  3. **Bước đệm sư phạm dẫn tới Chrono II**: Tác giả dùng Chrono I để người chơi hiểu khái niệm "thời gian là khóa", tạo tiền đề cho bài nâng cao Chrono II (với bánh răng cơ khí 2D chu kỳ 77 giây và spatial stride).

- 🕳️ **Bẫy tâm lý (The Rabbit Hole)**:
  - Một số người chơi có thể nghĩ đến mã hóa đối xứng hiện đại (AES với key là timestamp hash) hoặc nhầm lẫn giữa định dạng ngày tháng `YYYY-MM-DD` thay vì lấy toàn bộ chuỗi số `YYYYMMDDhhmmss`.

---

## 04. QUY TRÌNH GIẢI MÃ CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Thuật Toán Giải Mã
$$P_i = (C_i - K_{j \pmod{|K|}}) \pmod{26}$$

### 💻 PoC / Exploit Script Hoàn Chỉnh (`solve.py`)
```python
CIPHERTEXT = "ESUITO{gwfvb_xejqnf_nimgt_b_whhrlv}"
TIMESTAMP_KEY = "20260921143507"

def decrypt(ct: str, key_digits: str) -> str:
    pt = []
    key_idx = 0
    for c in ct:
        if c.isupper():
            shift = int(key_digits[key_idx % len(key_digits)])
            pt.append(chr((ord(c) - ord('A') - shift) % 26 + ord('A')))
            key_idx += 1
        elif c.islower():
            shift = int(key_digits[key_idx % len(key_digits)])
            pt.append(chr((ord(c) - ord('a') - shift) % 26 + ord('a')))
            key_idx += 1
        else:
            pt.append(c)
    return ''.join(pt)

if __name__ == "__main__":
    flag = decrypt(CIPHERTEXT, TIMESTAMP_KEY)
    print(f"[+] Flag captured: {flag}")
```

---

## 05. CHIẾN LỢI PHẨM (FLAG CAPTURE)
```text
CSSCTF{every_second_hides_a_secret}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật thu nạp**: Phân tích tấn công bản rõ đã biết trên biến thể mật mã cổ điển dòng (Classical Stream Cipher).
- 🛠️ **Tư duy giải quyết**: Luôn lập bảng sai phân modulo giữa bản mã và bản rõ giả định trước khi thử các thuật toán phức tạp.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Tuyệt đối không dùng Metadata công khai làm khóa**: Khóa mã hóa phải được sinh ngẫu nhiên bằng CSPRNG (`os.urandom` hoặc `/dev/urandom`), có entropy tối thiểu 128 bit.
- 🔒 **Sử dụng thuật toán mã hóa hiện đại**: Thay thế các phép dịch chuyển tuyến tính bằng mã hóa xác thực AEAD chuẩn công nghiệp (ChaCha20-Poly1305 hoặc AES-256-GCM).
