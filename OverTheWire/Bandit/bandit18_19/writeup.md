# Writeup: Bandit Level 18 → Level 19

## Objective
Lấy mật khẩu cho cấp độ tiếp theo (`bandit19`) được lưu trong tệp `readme` tại thư mục home của `bandit18`, vượt qua cơ chế tự động ngắt kết nối (`Byebye !`) do tệp `.bashrc` gây ra.

## Approach
- Xác định nguyên nhân khiến phiên SSH thông thường bị đóng ngay sau khi đăng nhập bằng cách khảo sát môi trường từ xa.
- Đọc và phân tích tệp kịch bản khởi động `~/.bashrc` của `bandit18`.
- Áp dụng kỹ thuật thực thi lệnh từ xa qua SSH hoặc vô hiệu hóa việc nạp `.bashrc` (`--norc`, `/bin/sh`) để đọc nội dung tệp `readme`.

## Step-by-Step Solution

### 1. Hiện tượng đăng xuất tự động
Khi đăng nhập tương tác thông thường:
```bash
ssh bandit18@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu `OQxXZjELndr90zuhOTDYBEomI0SZITXI`, sau khi màn hình chào mừng xuất hiện, kết nối lập tức bị ngắt:
```text
Byebye !
Connection to bandit.labs.overthewire.org closed.
```

### 2. Khảo sát tệp tin từ xa
Sử dụng tính năng thực thi lệnh từ xa của SSH để xem danh sách tệp mà không cần mở shell tương tác:
```bash
ssh bandit18@bandit.labs.overthewire.org -p 2220 "ls -la"
```
Kết quả cho thấy sự xuất hiện của hai tệp quan trọng:
- `readme`: Thuộc sở hữu của `bandit19`, nhóm `bandit18` có quyền đọc (`-rw-r----- 1 bandit19 bandit18 33 ... readme`).
- `.bashrc`: Tệp cấu hình khởi động của Bash (`-rw-r----- 1 bandit19 bandit18 3874 ... .bashrc`).

### 3. Điều tra nguyên nhân trong `.bashrc`
Đọc nội dung tệp `.bashrc` bằng lệnh từ xa:
```bash
ssh bandit18@bandit.labs.overthewire.org -p 2220 "cat .bashrc"
```
Quan sát ở cuối tệp, phát hiện đoạn mã phá hoại được chèn vào:
```bash
echo 'Byebye !'
exit 0
```
-> Đây chính là nguyên nhân khiến mọi phiên shell tương tác của Bash bị thoát ngay khi vừa khởi tạo.

### 4. Khai thác & Lấy mật khẩu

#### Cách 1: Đọc trực tiếp tệp `readme` từ xa (Khuyên dùng)
Vì lệnh thực thi từ xa không chạy qua giao diện shell tương tác, ta có thể đọc trực tiếp tệp `readme`:
```bash
ssh bandit18@bandit.labs.overthewire.org -p 2220 "cat readme"
```
Kết quả trả về:
```text
KpsOfPkcP7i1FlIExk2QEjyt6dw8dxZI
```

#### Cách 2: Mở Shell tương tác không nạp `.bashrc`
Nếu muốn duy trì một phiên làm việc tương tác bên trong máy chủ mà không bị thoát:
- **Sử dụng Bash với cờ `--norc`:**
  ```bash
  ssh -t bandit18@bandit.labs.overthewire.org -p 2220 "/bin/bash --noprofile --norc"
  ```
- **Hoặc chuyển sang dùng `/bin/sh`:**
  ```bash
  ssh -t bandit18@bandit.labs.overthewire.org -p 2220 "/bin/sh"
  ```
Sau khi vào được shell, chạy:
```bash
cat readme
```
Nhận chuỗi mật khẩu: `KpsOfPkcP7i1FlIExk2QEjyt6dw8dxZI`.

## Why It Works
1. **Bản chất của `.bashrc`**: Trong Linux, `~/.bashrc` là tệp kịch bản cấu hình tự động thực thi mỗi khi một shell tương tác (interactive shell) của Bash được tạo ra (nạp biến môi trường, alias, prompt). Lệnh `exit 0` đặt ở cuối tệp khiến tiến trình shell tự hủy ngay sau khi khởi động.
2. **Cơ chế Non-interactive Command của SSH**: Khi truyền một câu lệnh phía sau SSH (như `"cat readme"`), SSH khởi chạy câu lệnh trong chế độ không tương tác (non-interactive), không nạp tệp `.bashrc`, nhờ đó lệnh được thực thi bình thường.
3. **Cờ `--norc` và `/bin/sh`**:
   - `--norc`: Yêu cầu Bash khởi động mà không đọc tệp cấu hình cá nhân `~/.bashrc`.
   - `/bin/sh`: Là một trình shell tiêu chuẩn khác, không sử dụng và không đọc tệp `.bashrc` của Bash.
   - Cờ `-t` của SSH: Cấp phát một thiết bị đầu cuối ảo (Pseudo-terminal / TTY), cho phép duy trì giao diện tương tác với người dùng.

## Final Result
- Next User: `bandit19`
- Next Password: `KpsOfPkcP7i1FlIExk2QEjyt6dw8dxZI`

## What I Learned
- Bản chất và vòng đời của tệp `~/.bashrc`: Tác dụng cấu hình môi trường và rủi ro bảo mật khi bị chèn mã phá hoại (Shell Poisoning).
- Kỹ thuật thực thi lệnh từ xa thông qua SSH (Remote Command Execution) mà không cần mở shell tương tác.
- Kỹ thuật cấp phát thiết bị đầu cuối ảo (Pseudo-terminal) bằng cờ `-t` của SSH.
- Các phương pháp vượt rào shell (Shell Bypass): Sử dụng cờ khởi động `--norc` hoặc chuyển sang các chương trình shell thay thế (`/bin/sh`).