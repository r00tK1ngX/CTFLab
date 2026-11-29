# Bandit Level 13 → Level 14

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit13`
- Password: `qQYQiHOBPR8zR61qxYqX45quvihF2uzk`

## Objective
Mật khẩu cho cấp độ tiếp theo được lưu trong tệp `/etc/bandit_pass/bandit14` và chỉ có thể đọc được bởi người dùng `bandit14`. Ở cấp độ này, bạn không nhận được mật khẩu tiếp theo trực tiếp, mà nhận được một khóa SSH cá nhân (private SSH key) để đăng nhập vào cấp độ kế tiếp.

## Given Information
- Tệp khóa SSH cá nhân trong thư mục home: `sshkey.private`.
- Vị trí tệp mật khẩu của cấp độ tiếp theo: `/etc/bandit_pass/bandit14`.
