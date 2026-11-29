# Writeup: Bandit Level 15 → Level 16

## Objective
Gửi mật khẩu của cấp độ hiện tại (`bandit15`) tới cổng 30001 trên `localhost` thông qua kết nối được mã hóa SSL/TLS để lấy mật khẩu của `bandit16`.

## Approach
- Nhận diện sự khác biệt với cấp độ trước (Level 14): dịch vụ tại cổng 30001 không nhận kết nối văn bản thuần (plaintext) mà yêu cầu bắt tay mã hóa SSL/TLS.
- Sử dụng công cụ dòng lệnh hỗ trợ giao thức TLS/SSL (`openssl s_client`) để thiết lập kênh truyền bảo mật tới `localhost:30001`.
- Truyền mật khẩu của `bandit15` qua kênh TLS đã thiết lập để nhận mật khẩu của `bandit16`.

## Step-by-Step Solution
1. Đăng nhập vào tài khoản `bandit15`:
```bash
ssh bandit15@bandit.labs.overthewire.org -p 2220
```
   Nhập mật khẩu: `pbLYuZtTg4MgaqfJx8jbA9gKKGqM68A7`

2. Thiết lập kết nối mã hóa SSL/TLS bằng `openssl s_client`:
```bash
openssl s_client -connect localhost:30001
```
   - Chương trình thực hiện bắt tay TLS (TLS 1.3 Handshake), nhận chứng chỉ tự ký (Self-signed certificate `CN=SnakeOil`) từ máy chủ.
   - Sau khi hoàn tất bắt tay bảo mật, kênh truyền mở ra và đứng chờ dữ liệu đầu vào (stdin).

3. Gửi mật khẩu hiện tại:
   Dán mật khẩu của `bandit15` và nhấn `Enter`:
```text
pbLYuZtTg4MgaqfJx8jbA9gKKGqM68A7
```

4. Nhận kết quả phản hồi từ máy chủ:
```text
Correct!
kS0Hf0u5HiXFwKMKFqXvPdOTNGGa0X8V
```

5. Phương pháp thay thế (Tự động hóa bằng pipe hoặc redirection):
   - Sử dụng cờ `-ign_eof` để `openssl` không ngắt kết nối sớm khi đọc hết dữ liệu đầu vào:
```bash
cat /etc/bandit_pass/bandit15 | openssl s_client -connect localhost:30001 -ign_eof
```
   - Hoặc sử dụng cờ `-quiet` để ẩn bớt các thông tin chứng chỉ và chuyển hướng đầu vào:
```bash
openssl s_client -quiet -connect localhost:30001 < /etc/bandit_pass/bandit15
```

## Why It Works
Khi kết nối tới cổng 30001, dịch vụ yêu cầu một phiên bảo mật TLS:
1. `openssl s_client` đóng vai trò là một TLS client, gửi gói tin `Client Hello` và nhận `Server Hello` cùng chứng chỉ máy chủ.
2. Hai bên thỏa thuận bộ mã hóa (`TLS_AES_256_GCM_SHA384`) và tạo khóa phiên đối xứng.
3. Sau khi kênh truyền được mã hóa hoàn tất, mật khẩu gửi đi từ stdin được mã hóa trước khi truyền qua socket TCP tới máy chủ.
4. Máy chủ giải mã dữ liệu, so khớp đúng mật khẩu của `bandit15` và phản hồi mật khẩu của `bandit16`.

## Final Result
- Next User: `bandit16`
- Next Password: `kS0Hf0u5HiXFwKMKFqXvPdOTNGGa0X8V`

## What I Learned
- Phân biệt giữa kết nối thô (Plaintext TCP socket) và kết nối mã hóa (SSL/TLS socket).
- Bản chất và cách sử dụng `openssl s_client` để tương tác với các dịch vụ bảo mật bằng dòng lệnh.
- Quá trình bắt tay TLS (Handshake), chứng chỉ tự ký (Self-signed certificate) và các thông điệp phiên (Session Ticket).
- Cách khắc phục vấn đề ngắt kết nối do EOF khi pipe dữ liệu vào `openssl s_client` bằng cờ `-ign_eof` hoặc `-quiet`.
