# Writeup: Bandit Level 3 → Level 4

## Objective
Tìm và đọc tệp tin ẩn bên trong thư mục `inhere` để lấy mật khẩu `bandit4`.

## Approach
Trong Linux, bất kỳ tệp hoặc thư mục nào có tên bắt đầu bằng dấu chấm `.` đều được quy ước là tệp ẩn (dotfile). Khi chạy lệnh `ls` thông thường, hệ thống sẽ ẩn các tệp này đi để tránh rối mắt. Cần sử dụng tham số hiển thị tất cả tệp để phát hiện ra chúng.

## Step-by-Step Solution
1. Di chuyển vào thư mục mục tiêu:
   ```bash
   cd inhere
   ```

2. Liệt kê toàn bộ tệp tin, bao gồm cả tệp ẩn:
   ```bash
   ls -la
   ```
   - `-a` (all): Hiển thị tất cả tệp, không bỏ qua các tệp bắt đầu bằng dấu chấm `.`.
   - `-l` (long listing): Hiển thị định dạng chi tiết (quyền hạn, người sở hữu, kích thước, thời gian).

3. Đọc tệp tin ẩn tìm được:
   ```bash
   cat ...Hiding-From-You
   ```

## Why It Works
Tham số `-a` yêu cầu chương trình `ls` tắt bộ lọc mặc định đối với các mục có tiền tố là dấu chấm, cho phép người dùng nhìn thấy đầy đủ cấu trúc thư mục.

## Final Result
- Next User: `bandit4`
- Next Password: `xzTXq1rDJQVVAzdv5cHq1TQytTWufAMq`

## What I Learned
- Khái niệm tệp ẩn (dotfile): tệp có dấu `.` đứng đầu tên.
- Dấu `.` đại diện cho thư mục hiện tại; dấu `..` đại diện cho thư mục cha (parent directory).
- Lệnh `ls -la` và ý nghĩa tham số `-a` (all).
- Phân biệt màu sắc trực quan trên terminal (màu trắng thường là tệp văn bản thường, màu xanh biển là thư mục).
