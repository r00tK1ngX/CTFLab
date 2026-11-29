# Bandit Level 17 → Level 18

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit17`
- Access: Private Key (`open_ssh_private_key`) hoặc Password: `pWXMAZoxGC8JmDMfmT5MGEsobMM3vnj2`được lấy trong `cat /etc/bandit_pass/bandit17` khi truy cập vào bandit17 bằng Private Key

## Objective
Trong thư mục chính (homedirectory) có 2 tệp: `passwords.old` và `passwords.new`. Mật khẩu của cấp độ tiếp theo (`bandit18`) nằm trong `passwords.new` và là **dòng duy nhất bị thay đổi** giữa hai tệp này.

## Given Information
- Hai tệp dữ liệu: `passwords.old` và `passwords.new`.
- Vị trí: thư mục home (`~`).
- Điều kiện mật khẩu: Dòng duy nhất có sự khác biệt trong `passwords.new`.
- Các lệnh gợi ý: `cat`, `grep`, `ls`, `diff`.

## Environment
Máy chủ Linux nội bộ, người dùng `bandit17` đăng nhập bằng khóa SSH cá nhân.