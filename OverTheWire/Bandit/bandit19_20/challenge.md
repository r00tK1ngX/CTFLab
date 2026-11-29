# Bandit Level 19 → Level 20

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit19`
- Password: `KpsOfPkcP7i1FlIExk2QEjyt6dw8dxZI`

## Objective
Sử dụng tệp thực thi nhị phân (binary) có cờ `setuid` nằm trong thư mục home để lấy quyền truy cập và đọc mật khẩu của `bandit20` tại `/etc/bandit_pass/bandit20`.

## Given Information
- Tệp thực thi nhị phân có cờ `setuid` nằm trong thư mục home (`~`).
- Chạy chương trình không kèm đối số để xem cú pháp hướng dẫn sử dụng.
- Vị trí mật khẩu đích: `/etc/bandit_pass/bandit20`.
- Tài liệu gợi ý: Khái niệm `setuid` trên Linux.

## Environment
Máy chủ Linux nội bộ, người dùng `bandit19` có quyền thực thi một tệp nhị phân thuộc quyền sở hữu của `bandit20` có gắn cờ đặc biệt `setuid`.