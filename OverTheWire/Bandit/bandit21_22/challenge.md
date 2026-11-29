# Bandit Level 21 → Level 22

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit21`
- Password: `bW9kBv5WC3P4yoDyf12LSdGuNz5ka6hY`

## Objective
Một chương trình đang chạy tự động theo chu kỳ định sẵn thông qua dịch vụ lập lịch `cron`. Cần kiểm tra thư mục cấu hình `/etc/cron.d/` để tìm ra câu lệnh/kịch bản đang được thực thi và tìm cách lấy mật khẩu của cấp độ tiếp theo (`bandit22`).

## Given Information
- Dịch vụ lập lịch thời gian: `cron`.
- Thư mục cấu hình cần điều tra: `/etc/cron.d/`.
- Mật khẩu tiếp theo của: `bandit22`.
- Lệnh gợi ý: `cron`, `crontab`, `crontab(5)`.

## Environment
Máy chủ Linux nội bộ, có tiến trình chạy ngầm theo lịch trình hệ thống dưới danh nghĩa của người dùng `bandit22`.