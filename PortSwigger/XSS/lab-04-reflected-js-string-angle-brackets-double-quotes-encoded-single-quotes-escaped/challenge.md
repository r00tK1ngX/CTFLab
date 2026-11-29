# Lab: Reflected XSS into a JavaScript string with angle brackets and double quotes HTML-encoded and single quotes backslash-escaped

## Objective
Khai thác thành công lỗ hổng Cross-Site Scripting dạng phản xạ (Reflected XSS) nằm trong ngữ cảnh chuỗi JavaScript (`JavaScript String Context`), vượt qua cơ chế phòng thủ kép: mã hóa thực thể HTML (`< > "`) và cơ chế bọc ký tự thoát bằng dấu gạch chéo ngược (`\`) cho dấu nháy đơn (`'`) để thực thi câu lệnh `alert(1)`.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Practitioner (Chuyên sâu thực chiến)
- **Điểm tiếp nhận dữ liệu (Entry Point / Source)**: Tham số `search` trong HTTP GET Request trên thanh tìm kiếm (`/?search=...`).
- **Cơ chế phòng thủ của ứng dụng (Defense Mechanisms)**:
  1. Cặp dấu ngoặc nhọn `< >` và dấu ngoặc kép `"` bị mã hóa thành thực thể HTML (`&lt;`, `&gt;`, `&quot;`).
  2. Dấu nháy đơn `'` không bị mã hóa HTML nhưng được máy chủ tự động chèn thêm một dấu gạch chéo ngược `\` vào phía trước để biến thành `\'` (Backslash Escaping) nhằm ngăn chặn kỹ thuật bẻ chuỗi thông thường.
- **Lỗ hổng phòng thủ cốt lõi (Vulnerability Flaw)**:
  - Máy chủ chỉ tự động thêm dấu `\` trước dấu `'`, nhưng lại **bỏ quên không bọc ký tự thoát cho chính dấu gạch chéo ngược `\` do người dùng nhập vào**.

## Environment
- **URL bài lab**: `https://[lab-id].web-security-academy.net/`
- **Công cụ tác chiến**: Burp Suite Professional v2026.3.3 (Repeater)
- **Trình duyệt mục tiêu**: Chromium / Firefox
