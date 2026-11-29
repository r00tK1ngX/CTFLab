# Writeup: Bandit Level 22 → Level 23

## Objective
Tìm mật khẩu của cấp độ tiếp theo (`bandit23`) bằng cách phân tích kịch bản Shell (`.sh`) được lập lịch tự động bởi `cron` trong `/etc/cron.d/cronjob_bandit23` và đảo ngược quá trình tạo tên tệp tạm lưu mật khẩu.

## Approach
- Điều tra thư mục cấu hình Cron hệ thống tại `/etc/cron.d/` để tìm tệp cấu hình `cronjob_bandit23`.
- Đọc tệp cấu hình để xác định kịch bản thực thi `/usr/bin/cronjob_bandit23.sh` và danh tính người chạy (`bandit23`).
- Đọc và phân tích mã nguồn của kịch bản để hiểu thuật toán tạo tên tệp tạm (sử dụng hàm băm `md5sum` trên chuỗi `I am user bandit23`).
- Tự tái tạo lại giá trị của biến `$mytarget` trong terminal cá nhân để tìm ra tên tệp đích trong `/tmp/`.
- Đọc tệp đích để lấy mật khẩu của `bandit23`.

## Step-by-Step Solution

### 1. Đăng nhập vào Bandit 22
```bash
ssh bandit22@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu: `RYVux2rHEm9tiXHmLFzuR7Vhx6AZQMEz`

### 2. Điều tra tệp cấu hình Cron
Kiểm tra thư mục `/etc/cron.d/`:
```bash
cat /etc/cron.d/cronjob_bandit23
```
Kết quả hiển thị:
```text
@reboot bandit23 /usr/bin/cronjob_bandit23.sh  &> /dev/null
* * * * * bandit23 /usr/bin/cronjob_bandit23.sh  &> /dev/null
```
- Lịch trình: Chạy đều đặn mỗi phút (`* * * * *`).
- Danh tính thực thi: **`bandit23`**.
- Kịch bản thực thi: `/usr/bin/cronjob_bandit23.sh`.

### 3. Phân tích mã nguồn kịch bản `/usr/bin/cronjob_bandit23.sh`
Đọc nội dung kịch bản:
```bash
cat /usr/bin/cronjob_bandit23.sh
```
Nội dung:
```bash
#!/bin/bash

myname=$(whoami)
mytarget=$(echo I am user $myname | md5sum | cut -d ' ' -f 1)

echo "Copying passwordfile /etc/bandit_pass/$myname to /tmp/$mytarget"

cat /etc/bandit_pass/$myname > /tmp/$mytarget
```
Phân tích thuật toán:
1. `myname=$(whoami)`: Khi cron chạy dưới quyền của `bandit23`, biến `$myname` nhận giá trị là `"bandit23"`.
2. `mytarget=$(echo I am user $myname | md5sum | cut -d ' ' -f 1)`:
   - Tạo chuỗi văn bản: `"I am user bandit23"`.
   - Tính toán hàm băm MD5 (`md5sum`).
   - Cắt lấy 32 ký tự mã băm đầu tiên (`cut -d ' ' -f 1`).
3. Mật khẩu của `bandit23` được sao chép vào tệp: `/tmp/$mytarget`.

### 4. Tái hiện thuật toán tính toán tên tệp
Chạy trực tiếp thuật toán tính băm trong terminal với danh tính mục tiêu là `bandit23`:
```bash
mytarget=$(echo I am user bandit23 | md5sum | cut -d ' ' -f 1)
echo $mytarget
```
Kết quả chuỗi băm thu được:
```text
8ca319486bfbbc3663ea0fbe81326349
```
-> Tệp lưu mật khẩu chính là: `/tmp/8ca319486bfbbc3663ea0fbe81326349`.

### 5. Đọc mật khẩu Bandit 23
Đọc nội dung tệp đích:
```bash
cat /tmp/8ca319486bfbbc3663ea0fbe81326349
```
Kết quả:
```text
gKXDTAXnIz3OBxiPjRZ2uqutUlPZrBsw
```

## Why It Works
1. **Tính chất tất định của hàm băm (Deterministic Hashing)**: Cùng một chuỗi đầu vào (`"I am user bandit23"`), hàm băm MD5 sẽ luôn luôn cho ra duy nhất một kết quả đầu ra giống nhau (`8ca319486bfbbc3663ea0fbe81326349`). Do đó, dù ta không phải là `bandit23`, ta vẫn có thể tự tính trước được chính xác tên tệp mà kịch bản cron sẽ tạo ra.
2. **Kịch bản Cron chạy định kỳ**: Vì tác vụ chạy đều đặn mỗi phút dưới quyền `bandit23`, tệp `/tmp/8ca319486bfbbc3663ea0fbe81326349` liên tục được tạo mới và làm mới với nội dung mật khẩu hợp lệ.

## Final Result
- Next User: `bandit23`
- Next Password: `gKXDTAXnIz3OBxiPjRZ2uqutUlPZrBsw`

## What I Learned
- Kỹ năng phân tích và đọc hiểu mã nguồn Shell Script (`.sh`).
- Hiểu về cơ chế thay thế lệnh `$(...)` (Command Substitution) và đường ống xử lý chuỗi (`pipe`).
- Thuật toán băm MD5 và cách sử dụng các công cụ dòng lệnh `md5sum`, `cut`.
- Tư duy đảo ngược quá trình tạo dữ liệu (Reverse Engineering logic kịch bản) để dự đoán đường dẫn tệp đích. 