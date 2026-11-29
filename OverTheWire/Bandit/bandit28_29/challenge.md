# Bandit Level 28 → Level 29

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit28-git` (và `bandit28`)
- Password: `y8Yd2ssKcpHpud7UvOSOxwamRMzIGIeQ`

## Objective
Thực hiện sao chép (clone) kho lưu trữ mã nguồn Git từ xa (`ssh://bandit28-git@bandit.labs.overthewire.org:2220/home/bandit28-git/repo`) về máy tính cá nhân (local machine) thông qua giao thức SSH trên cổng `2220`. Sau đó tiến hành điều tra, phân tích lịch sử các phiên bản trong kho lưu trữ Git để tìm mật khẩu của `bandit29`.

## Given Information
- Địa chỉ Git Repository: `ssh://bandit28-git@bandit.labs.overthewire.org/home/bandit28-git/repo`
- Cổng dịch vụ: `2220`
- Mật khẩu xác thực: Dùng chung mật khẩu của người dùng `bandit28` (`y8Yd2ssKcpHpud7UvOSOxwamRMzIGIeQ`).
- Lệnh gợi ý: `git`.

## Environment
Máy tính cá nhân cục bộ (Local Machine / Kali Linux) cài đặt sẵn công cụ quản lý phiên bản `git`.
