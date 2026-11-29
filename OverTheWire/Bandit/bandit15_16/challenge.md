# Bandit Level 15 → Level 16

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit15`
- Password: `pbLYuZtTg4MgaqfJx8jbA9gKKGqM68A7`

## Objective
Lấy mật khẩu cho cấp độ tiếp theo bằng cách gửi mật khẩu của cấp độ hiện tại (`bandit15`) đến cổng 30001 trên `localhost` sử dụng mã hóa SSL/TLS.

## Given Information
- Dịch vụ đích: `localhost`
- Cổng kết nối (port): `30001`
- Yêu cầu bảo mật: Mã hóa SSL/TLS (Transport Layer Security)
- Dữ liệu gửi đi: Mật khẩu của `bandit15` (`pbLYuZtTg4MgaqfJx8jbA9gKKGqM68A7` hoặc đọc từ `/etc/bandit_pass/bandit15`)
- Lệnh gợi ý: `ssh`, `telnet`, `nc`, `ncat`, `socat`, `openssl`, `s_client`, `nmap`, `netstat`, `ss`

## Environment
Dịch vụ mạng nội bộ chạy trên máy chủ Bandit, lắng nghe trên cổng 30001 và yêu cầu thiết lập phiên mã hóa TLS trước khi truyền dữ liệu.
