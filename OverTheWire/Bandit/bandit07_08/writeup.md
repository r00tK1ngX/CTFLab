# Writeup: Bandit Level 7 → Level 8

## Objective
Tìm dòng chứa từ khóa `millionth` trong tệp `data.txt` có dung lượng rất lớn để lấy mật khẩu `bandit8`.

## Approach
Tệp `data.txt` chứa hàng chục nghìn đến hàng triệu dòng văn bản. Mở thủ công bằng trình soạn thảo hoặc đọc bằng `cat` sẽ làm treo terminal. Cần một công cụ chuyên biệt để lọc ra đúng dòng chứa từ khóa cần tìm: lệnh `grep`.

## Step-by-Step Solution
1. Sử dụng lệnh tìm kiếm văn bản theo mẫu:
   ```bash
   grep "millionth" data.txt
   ```
   - `grep`: Công cụ tìm kiếm văn bản theo mẫu (Global Regular Expression Print).
   - `"millionth"`: Từ khóa hoặc mẫu cần tìm.
   - `data.txt`: Tệp nguồn cần quét.

2. Quan sát kết quả:
   Lệnh hiển thị ngay lập tức dòng có dạng:
   `millionth    VR1ljMayciFxbnUokuQmJFw6QC9VKtub`

## Why It Works
`grep` quét tuần tự qua từng dòng của tệp trong bộ nhớ và chỉ in ra các dòng có chứa chuỗi con khớp với mẫu chỉ định, giúp trích xuất thông tin nhanh chóng từ tệp dung lượng lớn.

## Final Result
- Next User: `bandit8`
- Next Password: `VR1ljMayciFxbnUokuQmJFw6QC9VKtub`

## What I Learned
- Khái niệm tìm kiếm mẫu (pattern matching).
- Cách sử dụng lệnh `grep` để lọc nội dung văn bản trong tệp lớn.
