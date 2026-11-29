# Writeup: Bandit Level 6 → Level 7

## Objective
Tìm tệp tin 33 bytes thuộc sở hữu của user `bandit7` và group `bandit6` trên toàn bộ hệ thống file Linux.

## Approach
Vì không biết tệp nằm ở thư mục nào, phạm vi tìm kiếm phải bắt đầu từ thư mục gốc `/`. Do người dùng hiện tại (`bandit6`) là người dùng thông thường, việc quét toàn bộ hệ điều hành sẽ gặp hàng ngàn thư mục bị cấm quyền truy cập (`Permission denied`), làm tràn ngập màn hình và che lấp kết quả đúng. Do đó, cần chuyển hướng luồng lỗi (standard error) vào "hố đen" của Linux để chỉ giữ lại kết quả hợp lệ.

## Step-by-Step Solution
1. Thực hiện lệnh tìm kiếm trên toàn hệ thống kèm lọc lỗi:
   ```bash
   find / -user bandit7 -group bandit6 -size 33c 2>/dev/null
   ```
   - `find /`: Tìm kiếm bắt đầu từ thư mục gốc cao nhất của hệ điều hành (`/`).
   - `-user bandit7`: Lọc tệp thuộc người dùng `bandit7`.
   - `-group bandit6`: Lọc tệp thuộc nhóm `bandit6`.
   - `-size 33c`: Kích thước đúng 33 bytes.
   - `2>/dev/null`: Chuyển hướng luồng lỗi tiêu chuẩn (File descriptor số 2 - stderr) vào thiết bị đặc biệt `/dev/null` (nơi hủy bỏ mọi dữ liệu ghi vào).

2. Đọc nội dung tệp tìm được:
   ```bash
   cat /var/lib/dpkg/info/bandit7.password
   ```

## Why It Works
Hệ thống Linux phân định 3 luồng dữ liệu chuẩn:
- Luồng 0 (stdin): Đầu vào chuẩn.
- Luồng 1 (stdout): Đầu ra chuẩn (kết quả thành công).
- Luồng 2 (stderr): Luồng thông báo lỗi.
Bằng cách dùng `2>/dev/null`, toàn bộ thông báo lỗi quyền truy cập bị triệt tiêu, màn hình chỉ hiển thị duy nhất đường dẫn của tệp khớp với điều kiện.

## Final Result
- Next User: `bandit7`
- Next Password: `Bmnnvf82KzQlfxgAI2d1zYbr1u9pr3E3`

## What I Learned
- Tìm kiếm tệp theo quyền sở hữu người dùng (`-user`) và nhóm (`-group`).
- Bản chất các luồng dữ liệu chuẩn trong Linux (stdin: 0, stdout: 1, stderr: 2).
- Kỹ thuật chuyển hướng luồng lỗi (error redirection) `2>/dev/null` để lọc màn hình terminal khi quét hệ thống.
