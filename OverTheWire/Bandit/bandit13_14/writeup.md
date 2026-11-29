# Writeup: Bandit Level 13 → Level 14

## Objective
Sử dụng khóa cá nhân SSH (`sshkey.private`) để đăng nhập vào tài khoản `bandit14` trên chính máy chủ, sau đó đọc mật khẩu của `bandit14` trong `/etc/bandit_pass/bandit14`.

## Approach
Giao thức SSH hỗ trợ cơ chế xác thực bằng cặp khóa mã hóa bất đối xứng (Asymmetric Cryptography): Khóa công khai (Public Key) lưu trên server và Khóa riêng tư (Private Key) do người dùng giữ. Dùng tùy chọn `-i` của lệnh `ssh` để chỉ định khóa riêng tư khi đăng nhập vào `localhost` với tư cách `bandit14`.

## Step-by-Step Solution
1. Kiểm tra sự tồn tại của tệp khóa:
   ```bash
   ls -la
   ```
   Thấy tệp `sshkey.private`.

2. Đăng nhập vào tài khoản `bandit14` qua localhost:
   ```bash
   ssh -i ./sshkey.private bandit14@localhost -p 2220
   ```
   - `-i ./sshkey.private`: Chỉ định tệp khóa nhận dạng (identity file / private key) để xác thực thay vì nhập mật khẩu.
   - `bandit14@localhost`: Đăng nhập vào người dùng `bandit14` trên chính máy chủ hiện tại (`localhost`).
   - `-p 2220`: Cổng SSH của dịch vụ Bandit.

3. Đọc mật khẩu của `bandit14`:
   Sau khi đã chuyển sang shell của `bandit14`, truy cập vào tệp lưu trữ mật khẩu hệ thống:
   ```bash
   cat /etc/bandit_pass/bandit14
   ```

## Why It Works
SSH Server xác thực khóa công khai tương ứng đã được cấu hình trong `authorized_keys` của `bandit14`. Khi client xuất trình được khóa cá nhân hợp lệ, server cho phép đăng nhập mà không cần mật khẩu.

Lưu ý quan trọng về quyền bảo mật:
Nếu sao chép tệp `sshkey.private` sang máy khác, SSH client sẽ kiểm tra quyền truy cập của tệp. Nếu tệp có quyền đọc cho nhóm (`group`) hoặc người khác (`others`) như `644`, SSH sẽ từ chối kết nối với thông báo lỗi bảo mật (*"Permissions are too open"*). Bắt buộc phải thắt chặt quyền về `600` (`chmod 600 sshkey.private` - chỉ riêng chủ sở hữu được đọc và ghi) thì kết nối mới được phép thực hiện.

## Final Result
- Next User: `bandit14`
- Next Password: `aaWecNkG4FhxJQxz07uiwzVP6bJiYS65`

## What I Learned
- Cơ chế xác thực SSH bằng cặp khóa Public Key / Private Key (an toàn hơn rất nhiều so với mật khẩu thông thường).
- Tùy chọn `-i` trong lệnh `ssh`.
- Cơ chế bảo mật quyền hạn tệp tin khóa cá nhân của OpenSSH (`chmod 600`).
- Cấu trúc lưu trữ mật khẩu chuẩn của game OverTheWire Bandit: `/etc/bandit_pass/bandit<level>`.
