---
title: "orthogonal_singularity"
ctf_event: "CSS_CTF_2026"
category: "misc"
difficulty: "Easy / Medium / Hard"
points: 0
date: "2026-10-01"
operator: "r00tK1ngX"
flag: "CSS{...}"
tags: [misc]
---

# 🚩 [WRITEUP] orthogonal_singularity (MISC)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Lỗ hổng cốt lõi của bài thi là gì? (Ví dụ: Format String dẫn tới Overwrite GOT table, hay JWT Weak HMAC secret crack được bằng hashcat).
- **Mục tiêu**: Lấy flag nằm tại `/flag.txt` hoặc đọc từ response / database.
- **Lỗ hổng chính**: `...`

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (File & Checksec / HTTP Probing)
```bash
# Kiểm tra thuộc tính đề bài
file ./src/*
```

### B. Mổ Xẻ Điểm Gãy Mã Nguồn / Logic
- Đoạn mã nguồn hoặc logic có lỗ hổng:
```text
...
```
- **Cơ chế lỗi**: Giải thích vì sao đoạn code trên lại bị khai thác được khi truyền payload đặc biệt.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu người ra đề nghĩ gì khi thiết kế bài toán này.*

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Tác giả muốn người chơi phải học/nắm được kỹ thuật gì?
  - Tại sao tác giả lại áp dụng các filter/sandbox/seccomp này?

- 🕳️ **Bẫy tâm lý & Rabbit Holes (Tác giả đã gài bẫy ta ở đâu?)**:
  - Những manh mối giả mà tác giả cố tình để lại khiến ta mất thời gian.

- ⚡ **Intended Solve vs Unintended Solve**:
  - Bài này được giải theo đúng ý đồ tác giả hay tìm ra lỗi logic ngoài dự kiến?

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Phân tích điểm chèn dữ liệu (Injection / Overflow / Math flaw)...
2. **Bước 2**: Xây dựng payload vượt qua các cơ chế kiểm tra...
3. **Bước 3**: Kích hoạt payload và giải mã Flag.

### 💻 PoC / Exploit Script Hoàn Chỉnh
```python
# Xem chi tiết tại ./solve.py hoặc ./exploit.py
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
# Flag được lưu trữ trực tiếp tại file flag.txt trong thư mục này
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật mới học được**: 
- 🛠️ **Công cụ / Script cải tiến**: 
- ⚠️ **Sai lầm & Thời gian lãng phí**: 

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Cách vá lỗi triệt để**: 
- 🔒 **Biện pháp phòng thủ nhiều lớp (Defense-in-Depth)**: 
