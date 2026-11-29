# Writeup: Bandit Level 2 → Level 3

## Objective
Đọc nội dung tệp tin có tên chứa nhiều khoảng trắng để lấy mật khẩu `bandit3`.

## Approach
Shell (Bash) sử dụng dấu khoảng trắng (space) làm ký tự phân tách giữa các đối số (arguments). Nếu gõ `cat spaces in this filename`, shell sẽ hiểu bạn đang yêu cầu đọc 4 tệp riêng biệt: `spaces`, `in`, `this`, và `filename`. Để đọc một tệp duy nhất có khoảng trắng, cần gom nhóm hoặc vô hiệu hóa ý nghĩa đặc biệt của dấu cách.

## Step-by-Step Solution
1. Liệt kê tệp:
   ```bash
   ls -la
   ```
   Thấy tệp có tên chứa khoảng trắng.

2. Các phương pháp đọc nội dung:
   - **Cách 1: Thoát ký tự khoảng trắng bằng dấu gạch chéo ngược (Escape character):**
     ```bash
     cat spaces\ in\ this\ filename
     ```
     - Dấu `\` (backslash) đứng trước khoảng trắng báo cho shell biết dấu cách này thuộc về tên tệp, không phải ký tự phân tách tham số. (Có thể dùng phím `Tab` để shell tự động sinh ra dấu `\`).
   - **Cách 2: Bao bọc bằng dấu ngoặc kép hoặc ngoặc đơn (Quotes):**
     ```bash
     cat "spaces in this filename"
     ```
     - Cặp dấu `""` gom toàn bộ chuỗi bên trong thành một tham số duy nhất truyền cho `cat`.
   - **Cách 3: Kết hợp đường dẫn tương đối nếu tên tệp có ký tự đặc biệt:**
     ```bash
     cat ./"--spaces in file--"
     ```

## Why It Works
Việc sử dụng escape `\` hoặc dấu ngoặc kép giúp shell hiểu đúng chuỗi văn bản là một tên tệp duy nhất thay vì chia nhỏ thành nhiều tham số riêng rẽ.

## Final Result
- Next User: `bandit3`
- Next Password: `7ZZ2LFrykP2zEyvBl4m3clcL7tGYJPME`

## What I Learned
- Cơ chế phân tách tham số bằng khoảng trắng của shell Linux.
- Kỹ thuật thoát ký tự (escaping) bằng dấu `\`.
- Kỹ thuật trích dẫn (quoting) bằng dấu `""` hoặc `''`.
- Mẹo dùng phím `Tab` để tự động hoàn thành (autocomplete) và escape ký tự an toàn.
