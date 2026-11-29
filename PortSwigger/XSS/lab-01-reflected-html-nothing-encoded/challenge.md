# Lab: Reflected XSS into HTML context with nothing encoded

## Objective
Khai thác thành công lỗ hổng Cross-Site Scripting dạng phản xạ (Reflected XSS) trên chức năng tìm kiếm của trang web để thực thi mã JavaScript tùy ý, cụ thể là kích hoạt hàm `alert()`.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Apprentice (Cơ bản)
- **Điểm tiếp nhận dữ liệu (Entry Point / Attack Surface)**: Tham số `search` trong HTTP GET Request tại trang chủ (ô tìm kiếm bài viết blog).
- **Đặc điểm phòng thủ**: Ứng dụng không triển khai bất kỳ cơ chế kiểm tra (Validation), làm sạch (Sanitization) hay mã hóa đầu ra (Output Encoding) nào đối với dữ liệu người dùng (`nothing encoded`).

## Environment
- **URL bài lab**: Cấp phát động thông qua PortSwigger Academy (`https://[lab-id].web-security-academy.net/`)
- **Trình duyệt mục tiêu**: Bất kỳ trình duyệt web hiện đại nào (Chrome, Firefox, Chromium...)
