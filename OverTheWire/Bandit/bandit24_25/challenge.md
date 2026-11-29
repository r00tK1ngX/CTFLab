# Bandit Level 24 → Level 25

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit24`
- Password: `hVQMk3lJNsmQ7VF3ubyrNNBom7BOgVXv`

## Objective
Một tiến trình daemon đang lắng nghe trên cổng 30002 và sẽ trả về mật khẩu của `bandit25` nếu được cung cấp mật khẩu của `bandit24` kèm theo một mã PIN bí mật gồm 4 chữ số (từ 0000 đến 9999).
Cần thực hiện tấn công vét cạn (brute-force) toàn bộ 10.000 tổ hợp qua kết nối mạng duy nhất để tìm ra mã PIN và mật khẩu mới.

## Given Information
- Cổng dịch vụ: `30002` (truy cập nội bộ qua `localhost`).
- Định dạng gửi: `<bandit24_password> <4-digit-pin>`.
- Phạm vi mã PIN: `0000` đến `9999` (10.000 khả năng).
- Tính năng: Dịch vụ cho phép gửi liên tục nhiều mã PIN trên cùng một kết nối mà không cần ngắt/mở lại.

## Environment
Máy chủ Linux nội bộ, sử dụng công cụ mạng `nc` (netcat) kết hợp vòng lặp Bash hoặc kỹ thuật sinh chuỗi `brace expansion` để giải quyết.
