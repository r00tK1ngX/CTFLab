# Writeup: Bandit Level 0

## Objective
Kết nối thành công vào hệ thống Bandit qua SSH bằng tài khoản `bandit0`.

## Approach
Sử dụng công cụ dòng lệnh `ssh` có sẵn trên Linux/terminal để khởi tạo kết nối mã hóa tới máy chủ đích tại cổng 2220.

## Step-by-Step Solution
1. Thực hiện lệnh kết nối SSH:
   ```bash
   ssh bandit0@bandit.labs.overthewire.org -p 2220
   ```
   - `ssh`: Chương trình giao thức mạng mã hóa an toàn (Secure Shell).
   - `bandit0@...`: Chỉ định tên người dùng đăng nhập vào máy chủ.
   - `-p 2220`: Chỉ định số cổng kết nối (port). Mặc định SSH là cổng 22, nhưng Bandit sử dụng cổng 2220.

2. Nhập mật khẩu:
   Khi hệ thống yêu cầu mật khẩu (`password`), nhập `bandit0`. (Lưu ý: trên terminal Linux, ký tự mật khẩu sẽ không hiển thị khi gõ để đảm bảo an toàn).

## Why It Works
SSH tạo một kênh truyền thông được mã hóa giữa client (máy của bạn) và server, cho phép bạn điều khiển shell của người dùng `bandit0` từ xa một cách bảo mật.

## Final Result
- Current User: `bandit0`
- Session: Kết nối thành công tới shell của `bandit0`.

## What I Learned
- Khái niệm và cách dùng lệnh `ssh` để truy cập máy chủ từ xa.
- Ý nghĩa của cờ chỉ định cổng kết nối `-p` (port).
