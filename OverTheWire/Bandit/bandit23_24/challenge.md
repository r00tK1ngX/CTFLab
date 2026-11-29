# Bandit Level 23 → Level 24

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit23`
- Password: `gKXDTAXnIz3OBxiPjRZ2uqutUlPZrBsw`

## Objective
Một tiến trình lập lịch thời gian (`cron`) đang chạy tự động mỗi phút dưới quyền người dùng `bandit24`. Kịch bản này thực thi mọi tệp tin do `bandit23` tạo ra nằm trong thư mục `/var/spool/bandit24/foo/` rồi sau đó xóa đi. Cần viết một kịch bản khai thác đặt vào thư mục này để lấy mật khẩu của `bandit24`.

## Given Information
- Kịch bản lập lịch: `/usr/bin/cronjob_bandit24.sh`.
- Cấu hình: `/etc/cron.d/cronjob_bandit24`.
- Thư mục nhận lệnh: `/var/spool/bandit24/foo/`.
- Điều kiện thực thi: Tệp thuộc sở hữu của `bandit23` và có quyền thực thi.

## Environment
Máy chủ Linux nội bộ, tiến trình cron của `bandit24` chạy với chu kỳ 1 phút một lần.