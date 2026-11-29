# Bandit Level 16 → Level 17

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit16`
- Password: `kS0Hf0u5HiXFwKMKFqXvPdOTNGGa0X8V`

## Objective
Gửi mật khẩu của cấp độ hiện tại (`bandit16`) tới một cổng dịch vụ hợp lệ trong dải từ 31000 đến 32000 trên `localhost` có sử dụng mã hóa SSL/TLS để lấy thông tin đăng nhập cho `bandit17`.

## Given Information
- Dải cổng cần quét: `31000-32000`
- Mục tiêu: Tìm xem cổng nào trong dải đang mở, cổng nào sử dụng giao thức SSL/TLS và dịch vụ nào thực sự tiếp nhận mật khẩu (không phải dịch vụ phản hồi lặp lại - echo server).
- Dữ liệu cần gửi: Mật khẩu của `bandit16` (`kS0Hf0u5HiXFwKMKFqXvPdOTNGGa0X8V`)
- Lệnh gợi ý: `nmap`, `nc`, `ncat`, `socat`, `openssl`, `s_client`, `ssh`

## Environment
Máy chủ Bandit có nhiều tiến trình chạy ngầm trên các cổng từ 31000 đến 32000, bao gồm cả dịch vụ mã hóa SSL/TLS và các dịch vụ giả lập/echo.
