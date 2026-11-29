# Bandit Level 20 → Level 21

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit20`
- Password: `4pIjcunZ0fK2vmp3IwfG8Vf7VhxD6pOA`

## Objective
Trong thư mục home có một tệp nhị phân có cờ `setuid`. Chương trình này nhận tham số là một cổng mạng (port), sau đó chủ động kết nối tới cổng đó trên `localhost`, đọc một dòng văn bản và so khớp với mật khẩu của cấp độ hiện tại (`bandit20`). Nếu mật khẩu chính xác, nó sẽ gửi trả mật khẩu của cấp độ tiếp theo (`bandit21`).

## Given Information
- Tệp nhị phân có `setuid` nằm trong thư mục home (`suconnect`).
- Cơ chế hoạt động: Chương trình đóng vai trò là **Client** kết nối đến cổng ta chỉ định trên `localhost`.
- Mật khẩu cần đối chiếu: Mật khẩu hiện tại của `bandit20` (`4pIjcunZ0fK2vmp3IwfG8Vf7VhxD6pOA`).
- Các công cụ và kỹ thuật gợi ý: `ssh`, `nc`, `cat`, `bash`, `screen`, `tmux`, Quản lý tiến trình trong Unix (`bg`, `fg`, `jobs`, `&`, `CTRL-Z`).

## Environment
Máy chủ Linux nội bộ, yêu cầu người chơi phải tự tạo một dịch vụ mạng (listener) để đón kết nối từ chương trình setuid.