# Bandit Level 29 → Level 30

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit29-git` (và `bandit29`)
- Password: `Em7eGtqaMySwNFjCpwzzHhLhospOcdt0`

## Objective
Thực hiện sao chép (clone) kho lưu trữ mã nguồn Git từ xa (`ssh://bandit29-git@bandit.labs.overthewire.org:2220/home/bandit29-git/repo`) về máy tính cá nhân (local machine) thông qua giao thức SSH trên cổng `2220`. Sau đó tiến hành phân tích các nhánh (branches), thẻ (tags), hoặc lịch sử trong kho lưu trữ Git để tìm mật khẩu của `bandit30`.

## Given Information
- Địa chỉ Git Repository: `ssh://bandit29-git@bandit.labs.overthewire.org/home/bandit29-git/repo`
- Cổng dịch vụ: `2220`
- Mật khẩu xác thực: Dùng chung mật khẩu của người dùng `bandit29` (`Em7eGtqaMySwNFjCpwzzHhLhospOcdt0`).
- Lệnh gợi ý: `git`.

## Environment
Máy tính cá nhân cục bộ (Local Machine / Kali Linux) cài đặt sẵn công cụ quản lý phiên bản `git`.
