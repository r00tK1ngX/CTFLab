# Writeup: Bandit Level 17 → Level 18

## Objective
So sánh hai tệp `passwords.old` và `passwords.new` trong thư mục home để tìm ra dòng duy nhất bị thay đổi trong `passwords.new`, đó chính là mật khẩu của `bandit18`.

## Approach
- Hai tệp chứa danh sách mật khẩu có cấu trúc tương tự nhau. Việc tìm kiếm bằng mắt thường không khả thi do số lượng dòng lớn.
- Sử dụng công cụ so sánh tệp theo dòng `diff` để bóc tách sự khác biệt giữa hai tệp.
- Phân tích ký hiệu điều hướng của `diff` (`<` cho tệp cũ và `>` cho tệp mới) để lấy chính xác mật khẩu mới.

## Step-by-Step Solution
1. Đăng nhập vào `bandit17`:
   - Sử dụng Private Key:
     ```bash
     ssh -i ./open_ssh_private_key bandit17@bandit.labs.overthewire.org -p 2220
     ```
   - Hoặc sử dụng mật khẩu: `pWXMAZoxGC8JmDMfmT5MGEsobMM3vnj2`.

2. Kiểm tra hai tệp trong thư mục home:
   ```bash
   ls -la
   ```
   Xác nhận sự tồn tại của `passwords.old` và `passwords.new`.

3. So sánh hai tệp bằng lệnh `diff`:
   ```bash
   diff passwords.old passwords.new
   ```
   Kết quả trả về:
   ```text
   42c42
   < icUh23IUytZLIYhcCaXL18agiSIqymBc
   ---
   > OQxXZjELndr90zuhOTDYBEomI0SZITXI
   ```

4. Phân tích kết quả:
   - Dòng có dấu `<`: Thuộc về `passwords.old` (`icUh23IUytZLIYhcCaXL18agiSIqymBc`).
   - Dòng có dấu `>`: Thuộc về `passwords.new` (`OQxXZjELndr90zuhOTDYBEomI0SZITXI`).
   - Theo đề bài, mật khẩu nằm ở `passwords.new`, vì vậy mật khẩu chính là chuỗi bên cạnh dấu `>`: `OQxXZjELndr90zuhOTDYBEomI0SZITXI`.

## Why It Works
Lệnh `diff` so sánh từng dòng giữa hai tệp văn bản. Khi phát hiện sự khác biệt tại dòng 42 (`42c42` - line 42 changed), nó hiển thị nội dung của tệp thứ nhất trước (`<`), sau đó đến dấu phân cách `---`, và nội dung của tệp thứ hai (`>`). Điều này giúp cô lập chính xác nội dung thay đổi mà không cần duyệt thủ công hàng trăm dòng dữ liệu giống nhau.

## Final Result
- Next User: `bandit18`
- Next Password: `OQxXZjELndr90zuhOTDYBEomI0SZITXI`

## What I Learned
- Khái niệm so sánh tệp (file diffing) trong môi trường dòng lệnh Linux.
- Sử dụng công cụ `diff` và hiểu cách biểu diễn kết quả (`<` cho tệp nguồn, `>` cho tệp đích).
- Cách phân biệt giữa mật khẩu cũ và mật khẩu mới dựa trên thứ tự đối số truyền vào `diff`.