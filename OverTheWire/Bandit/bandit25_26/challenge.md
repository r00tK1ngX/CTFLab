# Bandit Level 25 → Level 26

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit25`
- Password: `SoHfqMOEqIX2IYKVciZxvgpR9a2Djx4P`

## Objective
Đăng nhập vào tài khoản `bandit26` từ `bandit25`. Shell đăng nhập của người dùng `bandit26` không phải là `/bin/bash` mà là một chương trình đặc biệt. Tìm hiểu chương trình đó là gì, nó hoạt động ra sao và cách thoát khỏi nó để lấy được shell tương tác và đọc mật khẩu của `bandit26`.

## Given Information
- Khóa SSH: File `bandit26.sshkey` nằm tại thư mục home của `bandit25`.
- Shell đăng nhập: Được chỉ định trong `/etc/passwd` cho `bandit26` là `/usr/bin/showtext`.
- Lệnh gợi ý: `ssh`, `cat`, `more`, `vi`, `ls`, `id`, `pwd`.

## Environment
Máy chủ Linux nội bộ, cấu hình login shell bị hạn chế bằng script phân trang `more`.
