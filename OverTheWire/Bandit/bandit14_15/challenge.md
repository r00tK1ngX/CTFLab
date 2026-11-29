# Bandit Level 14 → Level 15

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit14`
- Password: `aaWecNkG4FhxJQxz07uiwzVP6bJiYS65`

## Objective
Lấy mật khẩu cho cấp độ tiếp theo bằng cách gửi mật khẩu của cấp độ hiện tại (`bandit14`) tới cổng 30000 trên `localhost`.

## Given Information
- Dịch vụ lắng nghe tại: `localhost` (máy chủ hiện tại)
- Cổng kết nối (port): `30000`
- Dữ liệu cần gửi: Mật khẩu hiện tại của `bandit14` (`aaWecNkG4FhxJQxz07uiwzVP6bJiYS65` hoặc đọc từ `/etc/bandit_pass/bandit14`)
- Các lệnh gợi ý từ đề bài: `ssh`, `telnet`, `nc`, `openssl`, `s_client`, `nmap`

## Environment
Dịch vụ mạng nội bộ đang chạy trên chính máy chủ Bandit, lắng nghe kết nối TCP trên cổng 30000.
