# Bandit Level 22 → Level 23

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit22`
- Password: `RYVux2rHEm9tiXHmLFzuR7Vhx6AZQMEz`

## Objective
Một chương trình đang chạy tự động từ `cron` theo chu kỳ định sẵn. Cần kiểm tra cấu hình trong `/etc/cron.d/`, đọc và phân tích mã nguồn kịch bản Shell (`.sh`) để tính toán xem tệp lưu mật khẩu của cấp độ tiếp theo (`bandit23`) có tên là gì và nằm ở đâu trong hệ thống.

## Given Information
- Dịch vụ lập lịch: `cron`.
- Thư mục cấu hình: `/etc/cron.d/`.
- Kịch bản thực thi: `/usr/bin/cronjob_bandit23.sh`.
- Lệnh gợi ý: `cron`, `crontab`, `crontab(5)`.

## Environment
Máy chủ Linux nội bộ, tiến trình cron chạy dưới quyền `bandit23` tự động tính toán tên tệp tạm bằng hàm băm MD5 và lưu mật khẩu vào thư mục `/tmp/`.