# Bandit Level 30 → Level 31

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit30-git` (và `bandit30`)
- Password: `jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX`

## Objective
Thực hiện sao chép (clone) kho lưu trữ mã nguồn Git từ xa (`ssh://bandit30-git@bandit.labs.overthewire.org:2220/home/bandit30-git/repo`) về máy tính cá nhân (local machine) thông qua giao thức SSH trên cổng `2220`. Sau đó tiến hành phân tích các đối tượng đặc biệt trong Git (như Git Tags, Git Objects) để tìm mật khẩu của `bandit31`.

## Given Information
- Địa chỉ Git Repository: `ssh://bandit30-git@bandit.labs.overthewire.org/home/bandit30-git/repo`
- Cổng dịch vụ: `2220`
- Mật khẩu xác thực: Dùng chung mật khẩu của người dùng `bandit30` (`jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX`).
- Lệnh gợi ý: `git`.

## Environment
Máy tính cá nhân cục bộ (Local Machine / Kali Linux) cài đặt sẵn công cụ quản lý phiên bản `git`.
