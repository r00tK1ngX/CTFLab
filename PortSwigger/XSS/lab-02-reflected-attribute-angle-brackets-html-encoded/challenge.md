# Lab: Reflected XSS into attribute with angle brackets HTML-encoded

## Objective
Khai thác thành công lỗ hổng Cross-Site Scripting dạng phản xạ (Reflected XSS) nằm bên trong thuộc tính của thẻ HTML (Attribute Context) để thực thi hàm `alert()` trên trình duyệt nạn nhân.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Apprentice (Cơ bản)
- **Điểm tiếp nhận dữ liệu (Attack Surface / Entry Point)**: Tham số `search` trong HTTP GET Request trên thanh tìm kiếm blog (`/?search=...`).
- **Đặc điểm phòng thủ của ứng dụng (Defense Mechanism)**:
  - Ứng dụng đã triển khai cơ chế mã hóa HTML Entities chọn lọc: **Cặp dấu ngoặc nhọn `<` và `>` bị mã hóa thành `&lt;` và `&gt;`**.
  - **Lỗ hổng phòng thủ**: Máy chủ bỏ quên không mã hóa dấu ngoặc kép (`"`).

## Environment
- **URL bài lab**: Cấp phát động qua PortSwigger Academy (`https://[lab-id].web-security-academy.net/`)
- **Trình duyệt mục tiêu**: Google Chrome / Firefox / Chromium
