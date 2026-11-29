# Bandit Level 18 → Level 19

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit18`
- Password: `OQxXZjELndr90zuhOTDYBEomI0SZITXI`

## Objective
Mật khẩu cho cấp độ tiếp theo được lưu trong tệp `readme` tại thư mục home (`~`). Tuy nhiên, tệp `.bashrc` đã bị chỉnh sửa để tự động ngắt kết nối (`Byebye !`) ngay khi đăng nhập qua SSH. Cần tìm cách vượt qua tệp cấu hình khởi động này để đọc nội dung tệp `readme`.

## Given Information
- Tệp chứa mật khẩu: `readme`.
- Cơ chế cản trở: Hai dòng cuối của `~/.bashrc`:
  ```bash
  echo 'Byebye !'
  exit 0
  ```
- Lệnh gợi ý: `ssh`, `ls`, `cat`.

## Environment
Máy chủ Bandit giới hạn phiên đăng nhập tương tác mặc định của người dùng `bandit18`.