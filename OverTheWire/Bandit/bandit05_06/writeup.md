# Writeup: Bandit Level 5 → Level 6

## Objective
Tìm tệp tin thỏa mãn đồng thời 3 điều kiện (kích thước 1033 bytes, không thực thi, đọc được) trong cây thư mục phức tạp để lấy mật khẩu `bandit6`.

## Approach
Thư mục `inhere` chứa nhiều thư mục con nhiều tầng (`maybehere00`, `maybehere01`,...). Kiểm tra từng thư mục thủ công rất tốn thời gian. Cần sử dụng công cụ tìm kiếm tự động đệ quy (recursive search) theo thuộc tính tệp của Linux: lệnh `find`.

## Step-by-Step Solution
1. Di chuyển vào thư mục `inhere`:
   ```bash
   cd inhere
   ```

2. Xây dựng câu lệnh tìm kiếm kết hợp nhiều điều kiện:
   ```bash
   find . -type f -size 1033c ! -executable
   ```
   Hoặc:
   ```bash
   find . -readable -size 1033c
   ```
   - `find .`: Bắt đầu tìm kiếm từ thư mục hiện tại (`.`) và đi sâu vào toàn bộ thư mục con.
   - `-type f`: Chỉ xét các tệp tin thông thường (file), bỏ qua thư mục (directory).
   - `-size 1033c`: Chỉ chọn tệp có kích thước chính xác 1033 bytes (`c` đại diện cho bytes).
   - `! -executable`: Phủ định (`!`) quyền thực thi, nghĩa là tệp không có quyền chạy.
   - `-readable`: Tệp có quyền đọc đối với người dùng hiện tại.

3. Đọc nội dung tệp tìm được:
   ```bash
   cat ./maybehere07/.file2
   ```

## Why It Works
Lệnh `find` duyệt qua từng nút trong cây thư mục (directory tree) và áp dụng các biểu thức điều kiện logic. Chỉ những tệp thỏa mãn đồng thời tất cả các tiêu chí mới được in ra đường dẫn.

## Final Result
- Next User: `bandit6`
- Next Password: `pXa26xhMWaC2SvDotA4r9EgZkulOeSBW`

## What I Learned
- Kỹ thuật tìm kiếm đệ quy (recursive search) với lệnh `find`.
- Các đơn vị kích thước trong `find`:
  - `c`: bytes
  - `k`: kilobytes
  - `M`: megabytes
  - `G`: gigabytes
- Toán tử logic phủ định `!` trong bash/find.
