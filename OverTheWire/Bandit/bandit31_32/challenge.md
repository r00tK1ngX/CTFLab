# Bandit Level 31 → Level 32

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit31-git` (và `bandit31`)
- Password: `82NkymblpGBYmIXG6ZQ8YldBYstHpfUf`

## Objective
Thực hiện sao chép (clone) kho lưu trữ mã nguồn Git từ xa (`ssh://bandit31-git@bandit.labs.overthewire.org:2220/home/bandit31-git/repo`) về máy tính cá nhân (local machine) thông qua giao thức SSH trên cổng `2220`. Sau đó đọc kỹ hướng dẫn trong kho lưu trữ, thực hiện các thao tác chỉnh sửa tệp tin, xử lý quy tắc tệp ẩn (như `.gitignore`), tạo commit và đẩy ngược dữ liệu lên máy chủ từ xa (`git push`) để kích hoạt cơ chế kiểm tra (Git Hooks) nhằm trích xuất mật khẩu của `bandit32`.

## Given Information
- Địa chỉ Git Repository: `ssh://bandit31-git@bandit.labs.overthewire.org/home/bandit31-git/repo`
- Cổng dịch vụ: `2220`
- Mật khẩu xác thực: Dùng chung mật khẩu của người dùng `bandit31` (`82NkymblpGBYmIXG6ZQ8YldBYstHpfUf`).
- Lệnh gợi ý: `git`.

## Environment
Máy tính cá nhân cục bộ (Local Machine / Kali Linux) cài đặt sẵn công cụ quản lý phiên bản `git`.
