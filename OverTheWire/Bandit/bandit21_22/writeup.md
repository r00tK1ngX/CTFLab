# Writeup: Bandit Level 21 → Level 22

## Objective
Tìm mật khẩu của cấp độ tiếp theo (`bandit22`) bằng cách lần theo dấu vết của tác vụ định kỳ chạy bởi dịch vụ `cron` trong thư mục `/etc/cron.d/`.

## Approach
- Khảo sát thư mục cấu hình tác vụ định kỳ của hệ thống tại `/etc/cron.d/`.
- Xác định tệp cấu hình liên quan đến `bandit22` và phân tích lịch trình cũng như câu lệnh được thực thi.
- Phân tích mã nguồn kịch bản Shell (`.sh`) được gọi bởi `cron` để xác định luồng dữ liệu của mật khẩu.
- Truy cập tệp tạm đích được kịch bản tạo ra để trích xuất mật khẩu của `bandit22`.

## Step-by-Step Solution

### 1. Đăng nhập vào Bandit 21
```bash
ssh bandit21@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu: `bW9kBv5WC3P4yoDyf12LSdGuNz5ka6hY`

### 2. Điều tra cấu hình Cron trong `/etc/cron.d/`
Liệt kê các tệp cấu hình lập lịch hệ thống:
```bash
ls -la /etc/cron.d/
```
Kết quả hiển thị tệp cấu hình `cronjob_bandit22`:
```text
-rw-r--r-- 1 root root 120 Jun 24 14:58 cronjob_bandit22
```

### 3. Phân tích nội dung cấu hình `cronjob_bandit22`
Đọc nội dung tệp:
```bash
cat /etc/cron.d/cronjob_bandit22
```
Kết quả:
```text
@reboot bandit22 /usr/bin/cronjob_bandit22.sh &> /dev/null
* * * * * bandit22 /usr/bin/cronjob_bandit22.sh &> /dev/null
```
- Ký hiệu `* * * * *`: Tác vụ được lên lịch chạy đều đặn **cứ 1 phút một lần**.
- Danh tính thực thi: Chạy dưới quyền của người dùng **`bandit22`**.
- Kịch bản thực thi: `/usr/bin/cronjob_bandit22.sh`.
- Đầu ra `&> /dev/null`: Toàn bộ thông báo và lỗi bị hủy bỏ.

### 4. Phân tích kịch bản `/usr/bin/cronjob_bandit22.sh`
Đọc nội dung tệp kịch bản:
```bash
cat /usr/bin/cronjob_bandit22.sh
```
Nội dung bên trong:
```bash
#!/bin/bash
chmod 644 /tmp/t7O6lds9S0RqQh9aMcz6ShpAoZKF7fgv
cat /etc/bandit_pass/bandit22 > /tmp/t7O6lds9S0RqQh9aMcz6ShpAoZKF7fgv
```
Phân tích hành vi của kịch bản:
- Kịch bản chạy dưới quyền `bandit22`, do đó có quyền đọc tệp gốc `/etc/bandit_pass/bandit22`.
- Nó sao chép mật khẩu sang tệp tạm `/tmp/t7O6lds9S0RqQh9aMcz6ShpAoZKF7fgv`.
- Đồng thời cấp quyền `644` (`-rw-r--r--`) cho tệp tạm này, cho phép bất kỳ người dùng nào trên hệ thống (bao gồm `bandit21`) đều có quyền đọc.

### 5. Đọc mật khẩu Bandit 22
Đọc nội dung tệp tạm:
```bash
cat /tmp/t7O6lds9S0RqQh9aMcz6ShpAoZKF7fgv
```
Kết quả trả về mật khẩu:
```text
RYVux2rHEm9tiXHmLFzuR7Vhx6AZQMEz
```

## Why It Works
1. **Cơ chế hoạt động của `cron`**: Dịch vụ `cron` chạy ngầm ở cấp hệ thống và kích hoạt kịch bản theo chu kỳ thời gian định sẵn. Vì tác vụ được chỉ định chạy dưới quyền của `bandit22`, nó có đủ đặc quyền để truy cập các tệp nhạy cảm của người dùng này mà không bị hệ điều hành chặn.
2. **Lỗ hổng phân quyền tệp tạm (Insecure Temporary File & Permissions)**:
   - Thư mục `/tmp` là thư mục dùng chung của toàn bộ người dùng.
   - Việc thiết lập quyền `chmod 644` vô tình mở quyền đọc cho nhóm "Others" (toàn bộ người dùng khác trên máy chủ).
   - Tên tệp ngẫu nhiên không đủ để bảo vệ dữ liệu khi mã nguồn kịch bản tạo ra tệp đó lại được đặt ở chế độ đọc công khai trong `/usr/bin/`.

## Final Result
- Next User: `bandit22`
- Next Password: `RYVux2rHEm9tiXHmLFzuR7Vhx6AZQMEz`

## What I Learned
- Bản chất của dịch vụ lập lịch `cron` trong Linux và cách đọc cú pháp 5 trường thời gian (`* * * * *`).
- Kỹ năng trinh sát và kiểm tra các tác vụ định kỳ của hệ thống tại `/etc/cron.d/`.
- Nhận thức an ninh mạng: Rủi ro rò rỉ dữ liệu nhạy cảm do lỗi phân quyền tệp tạm khi tự động hóa kịch bản quản trị (Sysadmin/DevOps automation flaw).