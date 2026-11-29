# Writeup: Bandit Level 19 → Level 20

## Objective
Sử dụng tệp thực thi nhị phân có cờ `setuid` trong thư mục home để vượt qua giới hạn quyền hạn của `bandit19` và đọc mật khẩu của `bandit20` tại `/etc/bandit_pass/bandit20`.

## Approach
- Kiểm tra danh sách tệp và quyền hạn trong thư mục home để xác định tệp nhị phân có cờ `setuid`.
- Phân tích cơ chế hoạt động của `setuid`: chương trình chạy dưới danh nghĩa quyền hạn của chủ sở hữu tệp (Owner) thay vì người gọi lệnh.
- Thực thi chương trình kèm lệnh đọc tệp (`cat /etc/bandit_pass/bandit20`) để trích xuất mật khẩu với tư cách người dùng `bandit20`.

## Step-by-Step Solution

### 1. Khảo sát tệp tin và nhận diện cờ `setuid`
Kiểm tra thư mục home của `bandit19`:
```bash
ls -la
```
Kết quả hiển thị tệp nhị phân đặc biệt:
```text
-rwsr-x--- 1 bandit20 bandit19 14880 Jun 24 14:58 bandit20-do
```
Phân tích quyền hạn của `bandit20-do`:
- Chủ sở hữu (Owner): `bandit20`.
- Nhóm (Group): `bandit19`.
- Quyền hạn: `-rwsr-x---`. Chữ `s` ở vị trí quyền thực thi của Owner biểu thị cờ **`setuid` (Set User ID)**.

Kiểm tra loại tệp bằng lệnh `file`:
```bash
file bandit20-do
```
-> Xác nhận: `setuid ELF 32-bit LSB executable`.

### 2. Kiểm tra hướng dẫn sử dụng
Chạy chương trình không truyền đối số:
```bash
./bandit20-do
```
Kết quả trả về cú pháp sử dụng:
```text
Run a command as another user.
  Example: ./bandit20-do whoami
```

### 3. Kiểm chứng sự chuyển đổi quyền hạn (Real UID vs Effective UID)
- Chạy lệnh kiểm tra danh tính thông thường:
  ```bash
  whoami
  ```
  -> Kết quả: `bandit19` (quyền thực tế của người dùng hiện tại).
- Chạy lệnh thông qua `bandit20-do`:
  ```bash
  ./bandit20-do whoami
  ```
  -> Kết quả: `bandit20` (quyền hiệu lực được kế thừa từ chủ sở hữu tệp nhờ cờ `setuid`).

### 4. Khai thác & Đọc mật khẩu Bandit 20
- Thử đọc trực tiếp tệp mật khẩu:
  ```bash
  cat /etc/bandit_pass/bandit20
  ```
  -> Báo lỗi: `Permission denied` (do user `bandit19` không có quyền đọc).
- Sử dụng `bandit20-do` để đọc tệp với quyền của `bandit20`:
  ```bash
  ./bandit20-do cat /etc/bandit_pass/bandit20
  ```
  -> Kết quả hiển thị mật khẩu thành công:
  ```text
  4pIjcunZ0fK2vmp3IwfG8Vf7VhxD6pOA
  ```

## Why It Works
1. **Cơ chế Setuid (Set User ID)**: Bình thường trong Linux, một tiến trình chạy với danh tính của người thực thi (Real UID). Tuy nhiên, khi một tệp nhị phân được gán cờ `setuid`, hệ điều hành tự động gán **Effective UID (EUID)** của tiến trình bằng với UID của chủ sở hữu tệp (`bandit20`).
2. **Khả năng thực thi lệnh tùy ý (Command Execution)**: Chương trình `bandit20-do` nhận đối số từ dòng lệnh và chuyển tiếp trực tiếp đến các hàm thực thi hệ thống (như `execv`), cho phép người dùng chạy bất kỳ câu lệnh nào (kể cả `cat` hay mở shell) dưới danh nghĩa `bandit20`.
3. Khi `bandit20-do` gọi `cat /etc/bandit_pass/bandit20`, tiến trình mang quyền của `bandit20`, vượt qua cơ chế kiểm tra phân quyền của hệ thống tệp Linux và đọc thành công mật khẩu.

## Final Result
- Next User: `bandit20`
- Next Password: `4pIjcunZ0fK2vmp3IwfG8Vf7VhxD6pOA`

## What I Learned
- Khái niệm và nhận dạng cờ `setuid` trên hệ điều hành Linux (ký hiệu `s` trong chuỗi quyền `-rwsr-x---`).
- Sự khác biệt giữa **Real UID (UID thực tế của người gõ lệnh)** và **Effective UID (UID hiệu lực quyết định quyền truy cập tài nguyên)**.
- Rủi ro bảo mật nghiêm trọng của các tệp nhị phân `setuid`: Nếu một chương trình `setuid` cho phép thực thi lệnh tùy ý của người dùng, nó sẽ trở thành công cụ leo thang đặc quyền (Privilege Escalation) trực tiếp.