# Bandit Level 6 → Level 7

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit6`
- Password: `pXa26xhMWaC2SvDotA4r9EgZkulOeSBW`

## Objective
Mật khẩu cho cấp độ tiếp theo được lưu ở một nơi nào đó trên máy chủ (somewhere on the server) và thỏa mãn tất cả các điều kiện sau:
1. Thuộc sở hữu của người dùng `bandit7` (owned by user bandit7).
2. Thuộc sở hữu của nhóm `bandit6` (owned by group bandit6).
3. Kích thước chính xác 33 bytes.

## Given Information
- Phạm vi tìm kiếm: Toàn bộ hệ thống file (`/`).
- Tiêu chí: `-user bandit7`, `-group bandit6`, kích thước 33 bytes.
