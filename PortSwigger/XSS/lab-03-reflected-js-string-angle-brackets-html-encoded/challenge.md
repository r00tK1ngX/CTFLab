# Lab: Reflected XSS into a JavaScript string with angle brackets HTML encoded

## Objective
Khai thác thành công lỗ hổng Cross-Site Scripting dạng phản xạ (Reflected XSS) nằm bên trong chuỗi khai báo biến JavaScript (`JavaScript String Context`), vượt qua cơ chế phòng thủ mã hóa cặp dấu ngoặc nhọn `< >` để thực thi câu lệnh `alert(1)`.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Apprentice (Cơ bản)
- **Điểm tiếp nhận dữ liệu (Entry Point / Source)**: Tham số `search` trong HTTP GET Request trên thanh tìm kiếm (`/?search=...`).
- **Đặc điểm phòng thủ của ứng dụng (Defense Mechanism)**:
  - Cặp dấu ngoặc nhọn `<` và `>` bị mã hóa thành thực thể HTML (`&lt;` và `&gt;`).
  - **Lỗ hổng phòng thủ**: Dữ liệu phản xạ trực tiếp vào bên trong cặp dấu nháy đơn `'...'` của khối mã `<script>` mà **không thực hiện bọc ký tự thoát (escape backslash `\`) cho dấu nháy đơn `'`**.

## Environment
- **URL bài lab**: `https://[lab-id].web-security-academy.net/`
- **Trình duyệt mục tiêu**: Google Chrome / Firefox / Chromium
