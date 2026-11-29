# Writeup: Bandit Level 16 → Level 17

## Objective
Xác định cổng dịch vụ SSL/TLS chính xác trong dải cổng từ 31000 đến 32000 trên `localhost`, gửi mật khẩu của `bandit16` để lấy thông tin đăng nhập (SSH Private Key) cho `bandit17`.

## Approach
- Sử dụng `nmap` để rà soát toàn bộ dải cổng `31000-32000` nhằm tìm các cổng đang mở.
- Sử dụng cờ `-sV` của `nmap` để phân tích chi tiết phiên bản dịch vụ và giao thức: phân biệt các dịch vụ echo thông thường với dịch vụ SSL mục tiêu.
- Kết nối tới cổng dịch vụ xác thực bằng công cụ hỗ trợ SSL (`ncat --ssl` hoặc `openssl s_client`) và gửi mật khẩu của `bandit16`.
- Lưu chuỗi khóa OpenSSH Private Key nhận được về máy, cấp quyền truy cập an toàn (`chmod 600`) và sử dụng khóa để đăng nhập SSH vào `bandit17`.

## Step-by-Step Solution

### 1. Quét tìm các cổng đang mở
Từ phiên SSH của `bandit16`, thực hiện quét dải cổng từ 31000 đến 32000:
```bash
nmap localhost -p 31000-32000
```
Kết quả phát hiện 5 cổng TCP đang mở:
- `31046`, `31518`, `31691`, `31790`, `31960`.

### 2. Nhận diện dịch vụ và giao thức trên các cổng
Chạy quét phiên bản dịch vụ (`-sV`) trên 5 cổng vừa tìm thấy:
```bash
nmap -p 31046,31518,31691,31790,31960 localhost -sV
```
Phân tích kết quả trả về:
- Cổng `31046`, `31691`, `31960`: Chạy dịch vụ `echo` văn bản thô (gửi gì trả nấy, không có SSL).
- Cổng `31518`: Chạy `ssl/echo` (có SSL nhưng chỉ là dịch vụ lặp lại chuỗi gửi vào).
- Cổng `31790`: Chạy `ssl/unknown`. Đặc biệt, phần fingerprint của Nmap thu được chuỗi:
  `Wrong! Please enter the correct current password.`
  -> Đây chính là cổng của chương trình chấm điểm cần tìm!

### 3. Kết nối qua SSL và gửi mật khẩu
Sử dụng `ncat --ssl` kết nối tới cổng `31790`:
```bash
ncat --ssl localhost 31790
```
Dán mật khẩu của `bandit16` (`kS0Hf0u5HiXFwKMKFqXvPdOTNGGa0X8V`) và nhấn `Enter`:
```text
Correct!
-----BEGIN OPENSSH PRIVATE KEY-----
b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABlwAAAAdzc2gtcn
... (nội dung khóa bí mật OpenSSH) ...
-----END OPENSSH PRIVATE KEY-----
```

### 4. Lưu khóa và xử lý quyền truy cập tệp SSH
Thoát về máy cục bộ (`MSI`), lưu toàn bộ nội dung khối khóa vào tệp `open_ssh_private_key`.

Khi thử kết nối ngay với khóa:
```bash
ssh -i ./open_ssh_private_key bandit17@bandit.labs.overthewire.org -p 2220
```
Gặp lỗi từ chối của SSH client:
```text
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@         WARNING: UNPROTECTED PRIVATE KEY FILE!          @
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
Permissions 0644 for './open_ssh_private_key' are too open.
It is required that your private key files are NOT accessible by others.
This private key will be ignored.
Load key "./open_ssh_private_key": bad permissions
```

**Khắc phục**: Thu hồi quyền truy cập của nhóm người dùng khác và chỉ cho phép chủ sở hữu đọc/ghi:
```bash
chmod 600 open_ssh_private_key
```

### 5. Đăng nhập thành công vào Bandit 17
Thực hiện lại lệnh kết nối với khóa đã được cấp quyền hợp lệ:
```bash
ssh -i ./open_ssh_private_key bandit17@bandit.labs.overthewire.org -p 2220
```
Hệ thống đăng nhập thành công vào `bandit17@bandit:~$`.

## Why It Works
1. **Phân biệt dịch vụ**: Kẻ tạo thử thách cố tình đặt nhiều dịch vụ "chim mồi" (echo server) trên các cổng khác nhau. Quét Nmap với `-sV` giúp bóc tách được dịch vụ mục tiêu nhờ vào chuỗi phản hồi đặc trưng.
2. **Cơ chế xác thực khóa SSH**: Thay vì trả mật khẩu chuỗi, hệ thống tạo sẵn một cặp khóa RSA công khai/riêng tư. Khóa công khai (`public key`) đã được máy chủ thêm vào `~/.ssh/authorized_keys` của `bandit17`. Khi ta cung cấp khóa riêng tư (`private key`) qua cờ `-i`, giao thức SSH sẽ dùng toán học mã hóa bất đối xứng để xác thực danh tính mà không cần mật khẩu.
3. **Quy tắc bảo mật 0600 của SSH**: SSH client luôn yêu cầu tệp khóa riêng tư phải có quyền tối đa là `600` (`-rw-------`). Nếu tệp có quyền `644` (`-rw-r--r--`), người dùng khác trên cùng hệ thống có thể đọc lén khóa riêng tư, do đó SSH client tự động từ chối sử dụng khóa nhằm bảo vệ người dùng.

## Final Result
- Next User: `bandit17`
- Access Credential: SSH Private Key (`open_ssh_private_key`) hoặc Password: `pWXMAZoxGC8JmDMfmT5MGEsobMM3vnj2`

## What I Learned
- Kỹ năng trinh sát mạng (Reconnaissance): Quét dải cổng và nhận diện dịch vụ bằng `nmap -sV`.
- Kỹ năng lọc và phân tích dữ liệu: Nhận diện phản hồi đặc trưng giữa các dịch vụ gây nhiễu (echo vs authentication service).
- Cơ chế xác thực bất đối xứng qua SSH Private Key (`ssh -i`).
- Nguyên tắc bảo mật quyền tệp tin trong Linux: Bắt buộc cấp quyền `600` cho các tệp nhạy cảm (Private Key).