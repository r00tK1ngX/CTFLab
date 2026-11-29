# Lab: Reflected XSS into HTML context with most tags and attributes blocked

## Objective
Khai thác thành công lỗ hổng Cross-Site Scripting dạng phản xạ (Reflected XSS) ở cấp độ Practitioner khi ứng dụng triển khai Tường lửa ứng dụng web (WAF) nghiêm ngặt nhằm chặn hầu hết các thẻ HTML và thuộc tính sự kiện. Bằng phương pháp rà quét (Fuzzing) qua Burp Intruder, xác định thẻ `<body>` và sự kiện `onresize` duy nhất được bỏ sót, sau đó triển khai máy chủ Exploit Server để kích hoạt tự động hàm `print()`.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Practitioner (Chuyên sâu thực chiến)
- **Điểm tiếp nhận dữ liệu (Entry Point / Source)**: Tham số `search` trong HTTP GET Request trên thanh tìm kiếm (`/?search=...`).
- **Cơ chế phòng thủ của ứng dụng (WAF Defense Mechanism)**:
  - Danh sách đen (Blacklist) chặn hầu hết các thẻ HTML thông dụng (`<script>`, `<img>`, `<iframe>`, `<svg>`...) và trả về lỗi: `400 "Tag is not allowed"`.
  - Danh sách đen chặn hầu hết các thuộc tính sự kiện (`onload`, `onerror`, `onclick`, `onfocus`...) và trả về lỗi: `400 "Attribute is not allowed"`.
- **Lỗ hổng phòng thủ cốt lõi (Vulnerability Flaw)**:
  - WAF bỏ quên thẻ `<body>` (mã trạng thái `200 OK`).
  - WAF bỏ quên sự kiện `onresize` trên thẻ `<body>` (mã trạng thái `200 OK`).

## Environment
- **URL bài lab**: `https://0a570001035acd34806a03ec0075009f.web-security-academy.net/`
- **Exploit Server**: Máy chủ bẫy trung gian do PortSwigger cấp phát
- **Công cụ tác chiến**: Burp Suite Professional v2026.3.3 (Proxy, Repeater, Intruder)
- **Trình duyệt mục tiêu**: Chromium Browser
