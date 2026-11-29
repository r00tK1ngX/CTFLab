# Bandit Level 27 → Level 28

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit27-git` (và `bandit27`)
- Password: `STJLJBRRphMxKB392CT4iOr5CbzPU9ER`

## Objective
Thực hiện sao chép (clone) kho lưu trữ mã nguồn Git từ xa (`ssh://bandit27-git@bandit.labs.overthewire.org:2220/home/bandit27-git/repo`) về máy tính cá nhân (local machine) thông qua giao thức SSH với cổng mạng tùy chỉnh `2220`. Sau đó khảo sát các tệp tin trong kho lưu trữ để tìm mật khẩu của `bandit28`.

## Given Information
- Địa chỉ Git Repository: `ssh://bandit27-git@bandit.labs.overthewire.org/home/bandit27-git/repo`
- Cổng dịch vụ: `2220`
- Mật khẩu xác thực: Dùng chung mật khẩu của người dùng `bandit27`.
- Lệnh gợi ý: `git`.

## Environment
Máy tính cá nhân cục bộ (Local Machine / Kali Linux) cài đặt sẵn công cụ quản lý phiên bản `git`.
