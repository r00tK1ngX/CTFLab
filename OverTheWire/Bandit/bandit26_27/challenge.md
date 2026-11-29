# Bandit Level 26 → Level 27

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit26`
- Password: `jHdv2ELQhT22BkprMNDjybZDAkw1zeBJ`

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit27`) từ phiên làm việc của `bandit26`.

## Given Information
- File nhị phân SUID: Tệp `bandit27-do` nằm ngay tại thư mục home của `bandit26` (`~/bandit27-do`).
- Quyền hạn: `-rwsr-x--- 1 bandit27 bandit26`.
- Lệnh gợi ý: `ls`, `cat`, `id`.

## Environment
Máy chủ Linux nội bộ, phân quyền đặc biệt thông qua cơ chế SetUID (SUID).
