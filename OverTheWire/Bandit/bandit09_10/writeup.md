# Writeup: Bandit Level 9 → Level 10

## Objective
Trích xuất chuỗi mật khẩu có tiền tố dấu `=` từ tệp nhị phân `data.txt` để lấy mật khẩu `bandit10`.

## Approach
Tệp `data.txt` là tệp dữ liệu nhị phân chứa hầu hết các byte không in được. Nếu dùng `grep` trực tiếp có thể gặp thông báo "Binary file matches" mà không hiển thị nội dung chuỗi. Lệnh `strings` sinh ra để quét các tệp nhị phân và chỉ trích xuất các đoạn ký tự in được (mặc định từ 4 ký tự trở lên), sau đó ta dùng `grep` để lọc chuỗi chứa dấu `=`.

## Step-by-Step Solution
1. Trích xuất chuỗi in được và lọc chuỗi có dấu `=`:
   ```bash
   strings data.txt | grep "="
   ```
   Hoặc lọc chính xác chuỗi có từ 3 dấu `=` liên tiếp trở lên bằng regex:
   ```bash
   strings data.txt | grep -E '={3,}'
   ```
   - `strings data.txt`: Quét tệp nhị phân và xuất ra toàn bộ các chuỗi ký tự in được (printable characters).
   - `|`: Nối luồng dữ liệu sang bộ lọc.
   - `grep -E '={3,}'`: Dùng biểu thức chính quy mở rộng (extended regex) để lọc các dòng có 3 ký tự `=` liên tục trở lên.

## Why It Works
`strings` phân tích byte stream và bỏ qua toàn bộ các mã điều khiển hoặc byte nhị phân không hợp lệ, biến đổi nội dung nhị phân thành các dòng văn bản sạch để `grep` xử lý chính xác.

## Final Result
- Next User: `bandit10`
- Next Password: `B0s2khmbT9u0geKuOoVGW3JZKhndE3BG`

## What I Learned
- Cách xử lý tệp nhị phân bằng công cụ `strings`.
- Khái niệm biểu thức chính quy (regular expressions - regex) cơ bản với `grep -E`.
