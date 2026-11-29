# Writeup: Bandit Level 11 → Level 12

## Objective
Giải mã văn bản bị dịch chuyển 13 ký tự (ROT13) trong tệp `data.txt` để lấy mật khẩu `bandit12`.

## Approach
ROT13 là một dạng mật mã dịch chuyển Caesar cổ điển. Bảng chữ cái tiếng Anh có 26 ký tự, do đó khi dịch chuyển 13 vị trí, việc áp dụng ROT13 lần thứ hai sẽ đưa các ký tự trở lại vị trí ban đầu (A -> N, N -> A). Trong Linux, lệnh `tr` (translate) chuyên dùng để thay thế hoặc ánh xạ các tập ký tự theo quy tắc xác định.

## Step-by-Step Solution
1. Ánh xạ các ký tự dịch chuyển 13 bước bằng lệnh `tr`:
   ```bash
   cat data.txt | tr 'a-zA-Z' 'n-za-mN-ZA-M'
   ```
   - `cat data.txt`: Đọc nội dung văn bản đã bị xáo trộn.
   - `tr 'set1' 'set2'`: Ánh xạ từng ký tự thuộc `set1` sang ký tự tương ứng ở cùng chỉ số trong `set2`.
   - `a-z` được ánh xạ thành `n-za-m` (từ `a` chuyển thành `n`, `b` thành `o`, ..., `m` thành `z`, `n` thành `a`).
   - `A-Z` được ánh xạ tương tự thành `N-ZA-M`.

## Why It Works
Lệnh `tr` thay thế tức thời từng ký tự đơn lẻ khi luồng văn bản đi qua đường ống, khôi phục lại chính xác bản rõ ban đầu của chuỗi mật khẩu.

## Final Result
- Next User: `bandit12`
- Next Password: `GROozWPO8QyN0mGrjUkID0WCYkZiQxrN`

## What I Learned
- Bản chất của thuật toán mã hóa dịch chuyển Caesar và biến thể đối xứng ROT13.
- Cách sử dụng lệnh `tr` để thay thế và dịch chuyển tập ký tự trong shell.
