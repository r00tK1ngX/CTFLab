# Writeup: Bandit Level 1 → Level 2

## Objective
Đọc nội dung tệp tin có tên đặc biệt là `-` để lấy mật khẩu của `bandit2`.

## Approach
Trong môi trường Unix/Linux, hầu hết các câu lệnh đều quy ước dấu trừ `-` đứng một mình là đại diện cho luồng đầu vào chuẩn (standard input - stdin) chứ không phải tên tệp. Nếu gõ thẳng `cat -`, máy tính sẽ chờ người dùng nhập văn bản từ bàn phím thay vì đọc tệp `-`. Do đó, cần chỉ định rõ đường dẫn để shell hiểu đây là tệp tin.

## Step-by-Step Solution
1. Liệt kê tệp tin:
   ```bash
   ls -la
   ```
   Thấy tệp tin `-`.

2. Thử nghiệm và phân tích các cách đọc tệp:
   - **Cách 1 (Dùng đường dẫn tương đối - Khuyên dùng):**
     ```bash
     cat ./-
     ```
     - `./` chỉ định rõ vị trí là thư mục hiện tại. Shell hiểu chuỗi `./-` là đường dẫn đến tệp có tên `-` trong thư mục này, không còn nhầm lẫn với ký hiệu stdin.
   - **Cách 2 (Dùng chuyển hướng đầu vào):**
     ```bash
     cat < -
     ```
     - Toán tử `<` chuyển hướng dữ liệu của tệp `-` vào đầu vào (stdin) của lệnh `cat`.
   - **Cách 3 (Dùng cờ kết thúc tùy chọn):**
     ```bash
     cat -- -
     ```
     - Ký hiệu `--` báo hiệu kết thúc danh sách các tham số/tùy chọn (options), mọi chuỗi đứng sau nó đều được hiểu là đối số vị trí (positional arguments - tên tệp).

## Why It Works
Khi cung cấp tiền tố đường dẫn `./`, chương trình không nhận diện chuỗi ký tự đó là tùy chọn hay ký hiệu đặc biệt của terminal mà xử lý nó như một đường dẫn tệp thông thường (relative file path).

## Final Result
- Next User: `bandit2`
- Next Password: `PK8fYLZg2hnHSz83plBL1iEPKdD3QToB`

## What I Learned
- Ý nghĩa đặc biệt của ký tự `-` (đại diện cho `stdin`).
- Phân biệt đường dẫn tương đối (relative path) bắt đầu từ vị trí hiện tại (ví dụ `./-`) và đường dẫn tuyệt đối (absolute path) bắt đầu từ thư mục gốc `/` (ví dụ `/home/bandit1/-`).
- Các kỹ thuật xử lý tệp có tên đặc biệt: `cat ./-`, `cat < -`, `cat -- -`.
