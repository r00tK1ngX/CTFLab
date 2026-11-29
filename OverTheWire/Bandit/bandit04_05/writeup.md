# Writeup: Bandit Level 4 → Level 5

## Objective
Tìm tệp văn bản người đọc được trong số nhiều tệp nhị phân trong thư mục `inhere` để lấy mật khẩu `bandit5`.

## Approach
Thư mục `inhere` chứa nhiều tệp (`-file00`, `-file01`, ...). Phần lớn các tệp là dữ liệu nhị phân (binary/non-printable). Khi đọc nhị phân, màn hình xuất hiện các ký tự rác hoặc tiếng bíp. Cần kiểm tra định dạng hoặc đọc đồng loạt để tìm nội dung ASCII có nghĩa.

## Step-by-Step Solution
1. Di chuyển vào thư mục:
   ```bash
   cd inhere
   ```

2. Kiểm tra định dạng tất cả các tệp bằng lệnh `file`:
   ```bash
   file ./*
   ```
   - Lệnh `file` kiểm tra chữ ký dữ liệu (magic bytes) của từng tệp.
   - Kết quả: Hầu hết các tệp trả về là `data` (nhị phân), chỉ có đúng một tệp (ví dụ `-file07`) trả về `ASCII text`.

3. Đọc nội dung tệp chứa văn bản hoặc đọc toàn bộ bằng wildcard:
   ```bash
   cat ./*
   ```
   (Nhờ đọc đồng loạt, chuỗi mật khẩu dạng chữ in sẽ hiện rõ trên màn hình terminal giữa các ký tự không in được).
   Hoặc đọc chính xác tệp đã tìm ra:
   ```bash
   cat ./-file07
   ```

## Why It Works
Bảng mã ASCII định nghĩa các ký tự in được (khoảng từ mã 32 đến 126). Các tệp văn bản chỉ chứa các mã này kèm ký tự xuống dòng, giúp công cụ `file` dễ dàng phân biệt với dữ liệu nhị phân tùy ý.

## Final Result
- Next User: `bandit5`
- Next Password: `6C7h9GD8M6ai5nr7wo1RonrzFjj9yIrG`

## What I Learned
- Khái niệm dữ liệu đọc được (human-readable / ASCII text) đối chiếu với dữ liệu nhị phân (binary data).
- Bảng mã ASCII: khoảng mã từ 0-31 là ký tự điều khiển (control characters), 127+ là ký tự mở rộng không hiển thị bình thường.
- Lệnh `file` dùng để nhận diện loại tệp tin thực tế mà không cần phụ thuộc vào phần đuôi mở rộng.
- Dùng ký tự đại diện `*` (wildcard) kết hợp đường dẫn `./*` để xử lý hàng loạt tệp có tiền tố dấu trừ `-`.
