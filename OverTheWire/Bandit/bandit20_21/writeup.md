# Writeup: Bandit Level 20 → Level 21

## Objective
Sử dụng tệp nhị phân có cờ `setuid` trong thư mục home (`suconnect`) để lấy mật khẩu của cấp độ kế tiếp (`bandit21`). Tệp này đóng vai trò là một client chủ động kết nối tới cổng được chỉ định trên `localhost`, yêu cầu người dùng phải tự dựng một dịch vụ lắng nghe (listener) cung cấp mật khẩu của cấp độ hiện tại (`bandit20`).

## Approach
- Nhận diện sự đảo ngược vai trò mạng: Thay vì người dùng kết nối tới dịch vụ của máy chủ, chương trình mục tiêu (`suconnect`) lại kết nối ngược tới cổng của người dùng.
- Tự thiết lập một máy chủ lắng nghe (Listener) trên `localhost` bằng công cụ `nc` (Netcat) ở chế độ lắng nghe (`-l`).
- Sử dụng kỹ thuật chuyển hướng đầu vào (`<`) để cấp sẵn mật khẩu của `bandit20` từ tệp `/etc/bandit_pass/bandit20` cho Netcat.
- Đẩy tiến trình lắng nghe xuống chạy ngầm trong nền (`&`) nhằm giải phóng giao diện dòng lệnh trên cùng một phiên SSH, tránh xung đột cân bằng tải giữa các máy chủ (load balancing).
- Chạy chương trình `./suconnect <port>` để kích hoạt kết nối và nhận mật khẩu của `bandit21`.

## Step-by-Step Solution

### 1. Phân tích hiện tượng lỗi khi dùng 2 cửa sổ SSH
Khi mở 2 cửa sổ SSH riêng biệt:
- Cửa sổ 1: `nc -lvnp 55555`
- Cửa sổ 2: `./suconnect 55555`
-> Báo lỗi: `Could not connect`.
- **Nguyên nhân**: Hệ thống Bandit sử dụng cơ chế cân bằng tải (Load Balancing) với nhiều máy chủ con (`gibson-0`, `gibson-1`...). Hai phiên SSH vô tình kết nối vào hai máy chủ vật lý khác nhau, khiến kết nối tới `localhost` ở Cửa sổ 2 không thể tìm thấy cổng đang lắng nghe ở Cửa sổ 1.

### 2. Giải pháp tối ưu: Thực thi trên 1 Terminal duy nhất

1. Dọn dẹp các tiến trình mạng cũ đang bị kẹt hoặc chiếm dụng cổng:
   ```bash
   killall nc
   ```

2. Khởi tạo dịch vụ lắng nghe chạy ngầm với mật khẩu nạp sẵn:
   ```bash
   nc -l -p 55555 < /etc/bandit_pass/bandit20 &
   ```
   - `nc -l -p 55555`: Mở cổng TCP 55555 ở chế độ lắng nghe (Listen mode).
   - `< /etc/bandit_pass/bandit20`: Chuyển hướng nội dung tệp mật khẩu vào làm luồng dữ liệu chuẩn (stdin) sẵn sàng gửi đi ngay khi có kết nối.
   - `&`: Đẩy toàn bộ câu lệnh xuống chạy dưới dạng tiến trình nền (Background Job), lập tức trả lại dấu nhắc lệnh cho người dùng.

3. Kích hoạt chương trình kết nối:
   ```bash
   ./suconnect 55555
   ```

4. Kết quả phản hồi:
   - `suconnect` kết nối vào cổng `55555` trên `localhost`.
   - Tiến trình `nc` đang chạy ngầm gửi chuỗi mật khẩu của `bandit20` sang `suconnect`.
   - `suconnect` xác thực mật khẩu trùng khớp và truyền trả mật khẩu của `bandit21` ra màn hình.

## Why It Works
1. **Mô hình Client - Server đảo ngược (Tiền đề Reverse Connection)**: Chương trình `suconnect` được lập trình như một TCP client (`connect()`). Để giao tiếp với nó, ta phải tạo ra một TCP server (`bind()` và `listen()`). Netcat với cờ `-l` đảm nhiệm vai trò này.
2. **Kỹ thuật Input Redirection (`<`)**: Sử dụng toán tử chuyển hướng trực tiếp từ tệp tin giúp giữ luồng dữ liệu ổn định trong bộ đệm của hệ điều hành, tránh hiện tượng đóng sớm (EOF) thường gặp khi sử dụng đường ống `pipe` (`|`).
3. **Quản trị đa nhiệm (Unix Job Control)**: Dấu `&` cho phép thực thi đồng thời hai tiến trình phụ thuộc nhau trên một phiên điều khiển duy nhất (TTY) mà không cần mở nhiều cửa sổ hay cài đặt thêm công cụ quản lý màn hình.

## Final Result
- Next User: `bandit21`
- Next Password: `bW9kBv5WC3P4yoDyf12LSdGuNz5ka6hY`

## What I Learned
- Khái niệm mở cổng lắng nghe (Listener) và tư duy kết nối ngược (Reverse Connection).
- Cơ chế hoạt động của toán tử chạy ngầm `&` (Backgrounding) trong Unix/Linux.
- Tầm quan trọng của việc kiểm soát môi trường mạng phân tán (nhận biết vấn đề Load Balancer / Round-robin DNS).
- Cách giao tiếp liên tiến trình (IPC) an toàn qua socket mạng nội bộ (`localhost`).