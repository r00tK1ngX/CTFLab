# Writeup: Bandit Level 12 → Level 13

## Objective
Dịch ngược bản hexdump thành tệp nhị phân và giải nén qua nhiều lớp nén lồng nhau để lấy mật khẩu `bandit13`.

## Approach
- Thư mục home không có quyền ghi tệp mới, do đó cần tạo thư mục làm việc tạm thời trong `/tmp`.
- Chuyển đổi dữ liệu hexdump về dạng nhị phân ban đầu bằng lệnh `xxd -r`.
- Sử dụng lệnh `file` để kiểm tra chữ ký định dạng thực tế của từng lớp nén (gzip, bzip2, tar...), đổi tên tệp với phần mở rộng tương ứng bằng `mv`, và dùng công cụ giải nén phù hợp lặp lại cho đến khi thu được tệp văn bản ASCII cuối cùng.

## Step-by-Step Solution
1. Tạo thư mục làm việc tạm thời và sao chép dữ liệu:
   ```bash
   mktemp -d
   # Giả sử thư mục tạo ra là /tmp/tmp.sOmEhAsH
   cp data.txt /tmp/tmp.sOmEhAsH/
   cd /tmp/tmp.sOmEhAsH/
   ```

2. Dịch ngược hexdump về dạng nhị phân:
   ```bash
   xxd -r data.txt data
   ```
   - `xxd -r`: Đảo ngược (reverse) dữ liệu từ biểu diễn hexdump thành nhị phân.

3. Nhận diện và giải nén tuần tự từng lớp:
   - Kiểm tra: `file data` -> nhận diện `gzip compressed data`.
   - Đổi tên: `mv data data.gz`
   - Giải nén: `gzip -d data.gz`
   - Kiểm tra tiếp: `file data` -> nhận diện `bzip2 compressed data`.
   - Đổi tên: `mv data data.bz2`
   - Giải nén: `bzip2 -d data.bz2`
   - Kiểm tra tiếp: `file data` -> nhận diện `tar archive`.
   - Giải nén: `tar -xf data`
   - Lặp lại quy trình trên với `file`, `mv`, và các lệnh giải nén tương ứng cho đến khi `file` báo `ASCII text`.

4. Đọc mật khẩu cuối cùng:
   ```bash
   cat data
   ```

## Why It Works
Các định dạng tệp đều có chữ ký byte đặc trưng ở phần đầu (magic bytes). Lệnh `file` đọc các byte này để xác định chính xác thuật toán nén thay vì tin vào phần mở rộng tệp. Việc đổi tên với phần mở rộng đúng (`.gz`, `.bz2`) giúp các tiện ích giải nén như `gzip` chịu thực thi trên tệp.

## Final Result
- Next User: `bandit13`
- Next Password: `qQYQiHOBPR8zR61qxYqX45quvihF2uzk`

## What I Learned
- Khái niệm hexdump và cách phục hồi tệp nhị phân bằng `xxd -r`.
- Thư mục tạm `/tmp` trong Linux và lệnh tạo thư mục tạm an toàn `mktemp -d`.
- Tầm quan trọng của lệnh `file` và khái niệm magic bytes (chữ ký tệp).
- Kỹ thuật đổi tên tệp bằng `mv`.
- Các định dạng nén phổ biến trên Linux và cách giải nén (`gzip -d`, `bzip2 -d`, `tar -xf`).
