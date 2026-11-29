# Lab: Reflected XSS into HTML context with all tags blocked except custom ones

## Objective
Khai thác thành công lỗ hổng Reflected XSS khi Tường lửa (WAF) chặn toàn bộ các thẻ HTML tiêu chuẩn nhưng bỏ sót các thẻ tự chế (Custom Tags). Sử dụng thẻ tự chế `<xss>`, kết hợp thuộc tính `id`, `tabindex`, sự kiện `onfocus` và kỹ thuật điều hướng phân đoạn URL (`#id`) thông qua Exploit Server để tự động gọi hàm `alert(document.cookie)`.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Practitioner (Chuyên sâu thực chiến)
- **Điểm tiếp nhận dữ liệu**: Tham số `search` trong HTTP GET Request (`/?search=...`).
- **Cơ chế phòng thủ của ứng dụng (WAF)**:
  - Chặn toàn bộ các thẻ HTML chuẩn (`<script>`, `<img>`, `<iframe>`, `<body>`, `<svg>`...) với mã `400 "Tag is not allowed"`.
  - Ngoại lệ: Cho phép các thẻ tự chế (Custom Tags) như `<xss>` trả về mã `200 OK`.
- **Yêu cầu hoàn thành**:
  - Kích hoạt thành công hộp thoại `alert(document.cookie)` tự động mà không cần người dùng click chuột.

## Environment
- **URL bài lab**: `https://0ab400300453e59680c1448100540087.web-security-academy.net/`
- **Exploit Server**: Cung cấp sẵn bởi PortSwigger Academy
- **Công cụ tác chiến**: Burp Suite Professional v2026.3.3 (Intruder, Repeater)
