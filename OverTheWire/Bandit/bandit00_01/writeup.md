# Writeup: Bandit Level 0 → Level 1

## Objective
Tìm và đọc nội dung tệp `readme` để lấy mật khẩu đăng nhập tài khoản `bandit1`.

## Approach
Sau khi đăng nhập vào shell của `bandit0`, liệt kê các tệp trong thư mục hiện tại để xác định vị trí tệp `readme`, sau đó dùng lệnh đọc tệp văn bản chuẩn để xem nội dung.

## Step-by-Step Solution
1. Kiểm tra danh sách tệp tin trong thư mục hiện tại:
   ```bash
   ls
   ```
   Kết quả trả về tệp: `readme`.

2. Đọc nội dung tệp:
   ```bash
   cat readme
   ```
   - `cat` (concatenate): Lệnh đọc và in nội dung của tệp ra màn hình (standard output).

## Why It Works
Tệp `readme` là một tệp văn bản thường (plain text file) có quyền đọc đối với người dùng `bandit0`. Lệnh `cat` mở tệp và đẩy nội dung trực tiếp ra màn hình terminal.

## Final Result
- Next User: `bandit1`
- Next Password: `6y2kwnwK6grgvwvpvLaa2T1cpFEK`

## What I Learned
- Lệnh `ls` để liệt kê danh sách tệp/thư mục.
- Lệnh `cat` để đọc nội dung tệp văn bản.
