# Writeup: Bandit Level 8 → Level 9

## Objective
Tìm dòng văn bản xuất hiện duy nhất một lần trong tệp `data.txt` để lấy mật khẩu `bandit9`.

## Approach
Linux có lệnh `uniq` chuyên lọc các dòng trùng lặp. Tuy nhiên, `uniq` có một đặc điểm cơ bản: nó chỉ so sánh các dòng nằm kề liền nhau. Nếu các dòng giống nhau nằm rải rác ở đầu và cuối tệp, `uniq` sẽ không nhận biết được. Vì vậy, bắt buộc phải gom các dòng giống nhau lại cạnh nhau bằng lệnh sắp xếp (`sort`) trước, rồi mới dùng `uniq -u` để chỉ lấy dòng độc nhất.

## Step-by-Step Solution
1. Kết hợp sắp xếp và lọc dòng duy nhất bằng đường ống dẫn lệnh (pipe):
   ```bash
   sort data.txt | uniq -u
   ```
   - `sort data.txt`: Sắp xếp toàn bộ các dòng trong `data.txt` theo thứ tự bảng chữ cái.
   - `|` (pipe): Đường ống dẫn luồng kết quả đầu ra (stdout) của lệnh `sort` làm dữ liệu đầu vào (stdin) cho lệnh `uniq`.
   - `uniq -u` (`-u` viết tắt của unique): Chỉ in ra những dòng xuất hiện đúng một lần duy nhất, loại bỏ hoàn toàn các dòng có lặp lại.

## Why It Works
Sau khi `sort` gom tất cả các dòng giống nhau thành từng khối liên tiếp, `uniq -u` duyệt qua và loại bỏ tất cả các khối có từ 2 dòng trở lên, chỉ để lại duy nhất một dòng độc nhất chứa mật khẩu.

## Final Result
- Next User: `bandit9`
- Next Password: `EjmOSvuAu7sGAHqHVcBDPirRe9T03kxl`

## What I Learned
- Khái niệm đường ống lệnh (pipe `|`): ghép nối các chương trình nhỏ để tạo thành luồng xử lý dữ liệu mạnh mẽ.
- Lệnh `sort`: sắp xếp dữ liệu dòng.
- Lệnh `uniq` và tham số `-u`: lọc dòng độc nhất (yêu cầu dữ liệu phải được sắp xếp trước).
