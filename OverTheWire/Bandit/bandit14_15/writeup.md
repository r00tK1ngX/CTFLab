# Writeup: Bandit Level 14 → Level 15

## Objective
Gửi mật khẩu của cấp độ hiện tại (`bandit14`) tới cổng 30000 trên `localhost` để lấy mật khẩu của cấp độ kế tiếp (`bandit15`).

## Approach
- Xác định dịch vụ mạng đang chạy trên máy chủ cục bộ (`localhost`) tại cổng `30000`.
- Sử dụng công cụ kết nối mạng dòng lệnh để thiết lập kết nối TCP và truyền chuỗi mật khẩu qua luồng dữ liệu chuẩn (stdin).

## Step-by-Step Solution
1. Đăng nhập vào tài khoản `bandit14`:
   ```bash
   ssh bandit14@bandit.labs.overthewire.org -p 2220
   ```

2. Quá trình thử nghiệm và phân tích lỗi thực tế:
   - **Thử nghiệm 1 (Kiểm tra mạng cục bộ):**
     ```bash
     ping localhost
     ```
     -> Xác nhận giao diện mạng cục bộ (loopback interface `127.0.0.1`) phản hồi bình thường.
   - **Thử nghiệm 2 (Với telnet):**
     ```bash
     telnet localhost -p 30000
     ```
     -> Báo lỗi `invalid option -- 'p'`. Khác với `ssh`, `telnet` không dùng cờ `-p` để chỉ định cổng mà nhận cổng dưới dạng đối số trực tiếp: `telnet localhost 30000`.
   - **Thử nghiệm 3 (Với netcat có cờ -p):**
     ```bash
     nc localhost -p 30000
     ```
     -> Báo lỗi cú pháp. Trong lệnh `nc`, cờ `-p` dùng để chỉ định cổng nguồn (source port), không phải cổng đích (destination port).
   - **Thử nghiệm 4 (Cú pháp chuẩn của Netcat - Thành công):**
     ```bash
     nc localhost 30000
     ```
     Sau khi kết nối mở ra, dán mật khẩu của `bandit14` (`aaWecNkG4FhxJQxz07uiwzVP6bJiYS65`) và nhấn `Enter`.

3. Kết quả phản hồi từ máy chủ:
   ```text
   Correct!
   pbLYuZtTg4MgaqfJx8jbA9gKKGqM68A7
   ```

4. Phương pháp thay thế (Tự động hóa bằng pipe hoặc redirection):
   Thay vì nhập thủ công, có thể tận dụng tệp mật khẩu có sẵn trên hệ thống tại `/etc/bandit_pass/bandit14` kết hợp pipe `|`:
   ```bash
   cat /etc/bandit_pass/bandit14 | nc localhost 30000
   ```
   Hoặc chuyển hướng đầu vào `<`:
   ```bash
   nc localhost 30000 < /etc/bandit_pass/bandit14
   ```

## Why It Works
`nc` (Netcat) khởi tạo một kết nối TCP trực tiếp tới địa chỉ `localhost` (127.0.0.1) trên cổng `30000`. Khi kết nối thành công, mọi dữ liệu nhập vào từ bàn phím (stdin) sẽ được gửi thẳng tới dịch vụ đang lắng nghe ở cổng đó. Dịch vụ phía máy chủ so khớp chuỗi nhận được với mật khẩu hợp lệ của `bandit14`, xác nhận `Correct!` và phản hồi chuỗi mật khẩu của `bandit15`.

## Final Result
- Next User: `bandit15`
- Next Password: `pbLYuZtTg4MgaqfJx8jbA9gKKGqM68A7`

## What I Learned
- Bản chất của `localhost` (127.0.0.1) và khái niệm cổng mạng (network port).
- Công cụ `nc` (Netcat) - "con dao găm Thụy Sĩ" trong mạng máy tính, chuyên dùng để đọc/ghi dữ liệu thô qua kết nối mạng TCP/UDP.
- Phân biệt cú pháp truyền cổng: `ssh` dùng cờ `-p`, trong khi `nc` và `telnet` nhận số cổng dưới dạng đối số vị trí (positional argument): `<host> <port>`.
- Kỹ thuật tự động hóa truyền dữ liệu qua mạng bằng đường ống dẫn lệnh (pipe) hoặc chuyển hướng tệp (`<`).
