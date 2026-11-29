# Writeup: Bandit Level 10 → Level 11

## Objective
Giải mã dữ liệu Base64 trong tệp `data.txt` để lấy mật khẩu `bandit11`.

## Approach
Base64 là chuẩn mã hóa dùng 64 ký tự ASCII in được để biểu diễn dữ liệu nhị phân. Dữ liệu Base64 không phải là mật mã bảo mật (encryption) mà là một phương thức mã hóa định dạng (encoding). Linux tích hợp sẵn công cụ `base64` với tham số giải mã `-d` (decode).

## Step-by-Step Solution
1. Xem nội dung mã hóa:
   ```bash
   cat data.txt
   ```
   Thấy một chuỗi ký tự kết thúc bằng dấu `=`.

2. Giải mã bằng lệnh `base64`:
   ```bash
   base64 -d data.txt
   ```
   Hoặc dùng qua pipe:
   ```bash
   cat data.txt | base64 -d
   ```
   - `base64`: Chương trình mã hóa và giải mã chuẩn Base64.
   - `-d` (decode): Tùy chọn giải mã dữ liệu về dạng bản rõ ban đầu.

## Why It Works
Chương trình đọc các nhóm 4 ký tự Base64 (mỗi ký tự 6 bit) và chuyển đổi ngược lại thành các nhóm 3 byte nhị phân (mỗi byte 8 bit), khôi phục lại chuỗi văn bản gốc.

## Final Result
- Next User: `bandit11`
- Next Password: `pYfOY6HwUsDj5rL9UvyhU7MCmv8vN5Ro`

## What I Learned
- Khái niệm mã hóa định dạng (Encoding) khác với mã hóa bảo mật (Encryption): Base64 chỉ chuyển đổi cách biểu diễn dữ liệu, ai cũng có thể giải mã được nếu biết thuật toán.
- Cách sử dụng lệnh `base64 -d` để giải mã.
