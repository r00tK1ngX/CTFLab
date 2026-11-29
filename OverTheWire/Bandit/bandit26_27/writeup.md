# Writeup: Bandit Level 26 → Level 27

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit27`).
Sau khi đã chiếm được một shell Bash tương tác dưới quyền `bandit26`, người chơi cần tận dụng một file nhị phân đặc biệt (`bandit27-do`) nằm ngay trong thư mục home để đọc mật khẩu của `bandit27` từ `/etc/bandit_pass/bandit27`.

---

## Deep Dive: Phân Tích Toàn Bộ Kiến Thức & Câu Hỏi Cốt Lõi

### 1. Bản chất cơ chế SetUID (SUID) trong Linux
- **Quy tắc phân quyền thông thường**:
  - Trong Linux, khi một người dùng thực thi bất kỳ chương trình nào, tiến trình đó sẽ kế thừa quyền hạn và danh tính của chính người thực thi đó (**Real UID - RUID**).
  - Ví dụ: Nếu người dùng `bandit26` gõ `cat /etc/bandit_pass/bandit27`, lệnh `cat` chạy với quyền của `bandit26`. Do file mật khẩu chỉ cho phép `bandit27` đọc, hệ thống sẽ chặn lại với lỗi `Permission denied`.
- **Cơ chế SetUID (Set User ID)**:
  - SUID là cờ quyền đặc biệt được gắn trên file thực thi.
  - Khi một tệp có cờ SUID được kích hoạt, tiến trình sinh ra sẽ **chạy với đặc quyền của CHỦ SỞ HỮU (Owner) tệp tin đó**, thay vì quyền của người đang gõ lệnh.
  - Nói cách khác, SUID đóng vai trò như một "tấm thẻ ủy quyền tạm thời".

### 2. Mổ xẻ chuỗi phân quyền của `bandit27-do`
Khi quan sát bằng lệnh `ls -la`:
```text
-rwsr-x--- 1 bandit27 bandit26 14880 Jun 24 14:59 bandit27-do
```
Phân tích chi tiết 10 ký tự phân quyền:
- **Ký tự 1 (`-`)**: Tệp thông thường (regular file).
- **Cụm 3 ký tự kế tiếp (`rws` - User/Owner)**:
  - Thuộc sở hữu của `bandit27`.
  - Chữ `s` thay thế cho vị trí của chữ `x` (thực thi). Nó biểu thị rằng file này vừa có quyền thực thi, vừa được kích hoạt cờ **SetUID**.
  - *(Ghi chú: Nếu là chữ `S` in hoa, nghĩa là file có cờ SUID nhưng chủ sở hữu chưa cấp quyền thực thi `x`).*
- **Cụm 3 ký tự tiếp theo (`r-x` - Group)**:
  - Nhóm sở hữu là `bandit26`.
  - Người dùng `bandit26` có toàn quyền đọc (`r`) và thực thi (`x`) file này.
- **Cụm 3 ký tự cuối (`---` - Others)**:
  - Các người dùng khác trên hệ thống bị cấm hoàn toàn mọi quyền truy cập.

### 3. Phân biệt Real UID (RUID) và Effective UID (EUID)
Trong hệ thống Linux:
- **Real UID (RUID)**: Là danh tính thực của người dùng khởi chạy tiến trình (ở đây là `bandit26`, UID 11026).
- **Effective UID (EUID)**: Là danh tính mà nhân hệ điều hành (Kernel) sử dụng để kiểm tra quyền truy cập tài nguyên (đọc/ghi file, kết nối socket, gọi syscall).

#### Thí nghiệm kiểm chứng qua lệnh `id`:
Khi gõ lệnh `id` thông thường:
```bash
bandit26@bandit:~$ id
uid=11026(bandit26) gid=11026(bandit26) groups=11026(bandit26)
```
Khi chạy lệnh `id` thông qua `./bandit27-do`:
```bash
bandit26@bandit:~$ ./bandit27-do id
uid=11026(bandit26) gid=11026(bandit26) euid=11027(bandit27) groups=11026(bandit26)
```
**Quan sát quan trọng**: Xuất hiện thêm trường `euid=11027(bandit27)`. Điều này chứng minh tiến trình con đã được nâng quyền thực thi hợp lệ lên cấp độ người dùng `bandit27`!

### 4. Cơ chế hoạt động của `bandit27-do`
File `bandit27-do` được biên dịch từ mã nguồn C đóng vai trò là một chương trình bao đóng (**wrapper binary**):
- Nó nhận toàn bộ các tham số phía sau làm câu lệnh cần thực thi.
- Bên trong mã nguồn, nó gọi hàm hệ thống như `execvp()` để chạy câu lệnh mà người dùng chỉ định.
- Vì tiến trình `bandit27-do` có EUID của `bandit27`, lệnh con sinh ra (`cat`) thừa hưởng toàn bộ quyền đọc đối với file `/etc/bandit_pass/bandit27`.

---

## Common Pitfalls: Các Lỗi Thực Tế Thường Gặp

| STT | Lỗi gặp phải | Nguyên nhân gốc rễ | Cách khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Báo lỗi `Permission denied` khi đọc pass | Gõ trực tiếp `cat /etc/bandit_pass/bandit27` mà không đi qua `./bandit27-do`. | Luôn đặt tiền tố `./bandit27-do` trước câu lệnh cần thực thi. |
| **2** | Chạy `./bandit27-do` nhưng không có kết quả | Không truyền câu lệnh nào phía sau cho chương trình thực thi. | Truyền đầy đủ lệnh và đối số: `./bandit27-do <command> [args]`. |
| **3** | Nghĩ rằng cần phải chuyển hẳn user (`su bandit27`) | Hiểu nhầm rằng SUID phải mở ra một shell hoàn chỉnh mới làm việc được. | SUID cho phép chạy đơn lẻ từng lệnh dưới quyền người khác mà không cần biết mật khẩu đăng nhập của họ. |

---

## Step-by-Step Solution

### 1. Kiểm tra danh sách file trong thư mục home của `bandit26`
Sau khi thoát ra shell tương tác ở bài trước, kiểm tra danh sách file:
```bash
bandit26@bandit:~$ ls -la
```
Kết quả hiển thị file nhị phân có cờ SUID:
```text
-rwsr-x--- 1 bandit27 bandit26 14880 Jun 24 14:59 bandit27-do
```

### 2. Xác thực cơ chế nâng quyền SUID qua lệnh `id`
Chạy thử nghiệm kiểm tra danh tính:
```bash
bandit26@bandit:~$ ./bandit27-do id
```
Kết quả xác nhận quyền hạn hữu hiệu:
```text
uid=11026(bandit26) gid=11026(bandit26) euid=11027(bandit27) groups=11026(bandit26)
```

### 3. Đọc mật khẩu của `bandit27`
Thực thi lệnh `cat` thông qua `./bandit27-do` để đọc file mật khẩu được bảo vệ:
```bash
bandit26@bandit:~$ ./bandit27-do cat /etc/bandit_pass/bandit27
```
Kết quả thu được mật khẩu của `bandit27`:
```text
<bandit27_password>
```

---

## Why It Works
1. **Tính năng kế thừa cờ SetUID (SetUID Bit Inheritance)**: Khi một chương trình có cờ SUID được thực thi, nhân Linux gán quyền `euid` bằng UID của người sở hữu (`bandit27`).
2. **Quyền hạn truy cập tệp tin**: File `/etc/bandit_pass/bandit27` có quyền `-r-------- 1 bandit27 bandit27`. Do tiến trình con sinh ra mang `euid=11027(bandit27)`, hệ thống cho phép đọc tệp tin một cách hợp lệ.
3. **Lỗ hổng leo thang đặc quyền (Arbitrary Command Execution via SUID)**: Việc trao quyền cho người dùng cấp thấp chạy một chương trình SUID có khả năng thực thi lệnh tùy ý tương đương với việc trao hoàn toàn tài khoản cấp cao đó.

---

## Final Result
- **Next User:** `bandit27`
- **Next Password:** `STJLJBRRphMxKB392CT4iOr5CbzPU9ER`

---

## What I Learned
- **Bản chất cơ chế SetUID (SUID)**: Hiểu rõ nguyên lý hoạt động của SUID bit và ký tự `s` trong chuỗi quyền hạn `-rwsr-x---`.
- **Phân biệt Real UID và Effective UID**: Nắm vững sự khác nhau giữa RUID (người gõ lệnh) và EUID (quyền hạn thực thi mà Kernel dùng để kiểm soát truy cập).
- **Nguy cơ bảo mật của SUID Binaries**: Nhận thức được rủi ro leo thang đặc quyền nghiêm trọng nếu một chương trình SUID cho phép chạy các lệnh tùy ý mà không được giới hạn chặt chẽ.
