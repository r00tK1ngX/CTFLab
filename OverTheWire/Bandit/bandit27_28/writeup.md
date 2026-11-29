# Writeup: Bandit Level 27 → Level 28

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit28`).
Bắt đầu từ cấp độ này, thử thách chuyển dịch sang chuyên đề về hệ thống quản lý phiên bản Git. Người chơi cần thực hiện sao chép (clone) kho mã nguồn từ xa (`ssh://bandit27-git@bandit.labs.overthewire.org:2220/home/bandit27-git/repo`) về máy tính cá nhân thông qua giao thức SSH với cổng mạng tùy chỉnh `2220`, sau đó phân tích các tệp tin trong kho lưu trữ để trích xuất mật khẩu của `bandit28`.

---

## Deep Dive: Phân Tích Toàn Bộ Kiến Thức & Câu Hỏi Cốt Lõi

### 1. Giới thiệu chuyên đề Git & An toàn thông tin (Git Security)
- **Git là gì?**: Git là hệ thống quản lý phiên bản phân tán (**Distributed Version Control System - DVCS**), dùng để theo dõi sự thay đổi của mã nguồn trong quá trình phát triển phần mềm.
- **Tại sao Git lại xuất hiện trong CTF & An toàn thông tin?**
  - Trong thực tế (DevSecOps, Pentest, Bug Bounty), các kho mã nguồn Git thường xuyên trở thành mục tiêu tấn công hàng đầu do lỗi rò rỉ thông tin từ con người:
    - Vô tình commit các thông tin nhạy cảm: Mật khẩu, API Keys, Database Credentials, SSH Private Keys.
    - Lịch sử commit cũ chứa thông tin mật bị xóa ở commit sau nhưng vẫn còn lưu trong cơ sở dữ liệu đối tượng của Git (Git Object Database).
    - Cấu hình file `.gitignore` không chặt chẽ hoặc bỏ sót file nhạy cảm.

### 2. Giao thức Git over SSH và cú pháp chỉ định cổng mạng
- **Cơ chế Git over SSH**: Git sử dụng SSH làm lớp vận chuyển (**Transport Layer**) an toàn. Mọi dữ liệu đẩy lên (push) hoặc kéo về (pull/clone) đều được mã hóa bằng thuật toán mã hóa của SSH và xác thực bằng tài khoản người dùng.
- **Cạm bẫy cú pháp cổng tùy chỉnh (Custom Port Syntax)**:
  - Trong câu lệnh SSH thông thường, ta chỉ định cổng bằng cờ `-p <port>` (ví dụ `ssh user@host -p 2220`).
  - Tuy nhiên, lệnh `git clone` **hoàn toàn không hỗ trợ cờ -p**! Nếu gõ `git clone ... -p 2220`, Git sẽ báo lỗi cú pháp: `fatal: unknown switch p`.
  - **Chuẩn định dạng URL của Git (RFC 3986)**: Khi sử dụng giao thức `ssh://`, cổng mạng bắt buộc phải được đặt liền sau tên máy chủ (hostname) và ngăn cách bằng dấu hai chấm `:`:
    ```text
    ssh://[user@]host[:port]/path/to/repo
    ```
    Do đó, cú pháp chính xác là:
    ```text
    ssh://bandit27-git@bandit.labs.overthewire.org:2220/home/bandit27-git/repo
    ```

### 3. Tiến trình `git clone` diễn ra như thế nào ở tầng dưới?
Khi bạn gõ lệnh `git clone ssh://...`:
1. **Khởi tạo kết nối SSH**: Git gọi client SSH cục bộ để bắt tay với máy chủ tại cổng 2220.
2. **Xác thực danh tính**: Máy chủ yêu cầu nhập mật khẩu của người dùng `bandit27-git`.
3. **Kích hoạt Daemon phía server**: Sau khi xác thực thành công, máy chủ tự động thực thi tiến trình `git-upload-pack` để đóng gói dữ liệu kho lưu trữ.
4. **Đồng bộ đối tượng (Git Objects)**: Máy khách tải về toàn bộ các đối tượng nén (Commits, Trees, Blobs), giải nén và tái tạo thư mục làm việc (**Working Tree**) trên máy bạn.

### 4. Cấu trúc của một kho lưu trữ Git cục bộ
Sau khi clone hoàn tất, một thư mục tên là `repo` xuất hiện:
- Thư mục ẩn `.git/`: Trái tim của kho lưu trữ, chứa cơ sở dữ liệu đối tượng, con trỏ HEAD, cấu hình remote và toàn bộ lịch sử commit.
- Cây làm việc (Working Tree): Các tệp tin thực tế được giải nén ra ở commit mới nhất để người dùng đọc và chỉnh sửa (ở bài này là tệp `README`).

---

## Common Pitfalls: Các Lỗi Thực Tế Đã Gặp Phải

| STT | Lỗi gặp phải | Nguyên nhân gốc rễ | Cách khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Báo lỗi `fatal: unknown switch p` | Dùng cờ `-p 2220` của lệnh SSH đặt vào lệnh `git clone`. | Đặt cổng trực tiếp vào URL: `:2220` ngay sau tên miền máy chủ. |
| **2** | Quên tiền tố `ssh://` khi ghi cổng | Cú pháp SCP-like (`user@host:path`) không hỗ trợ số cổng. Nếu viết `host:2220/path` Git sẽ hiểu `2220` là tên thư mục. | Bắt buộc phải có tiền tố `ssh://` ở đầu URL. |
| **3** | Chạy lệnh clone trên server Bandit thay vì máy cá nhân | Đề bài yêu cầu clone từ máy cục bộ; máy chủ Bandit có thể bị giới hạn quyền hoặc không thuận tiện lưu trữ. | Chạy lệnh trực tiếp trên terminal Kali Linux của máy cá nhân. |
| **4** | Gõ mật khẩu không thấy hiện ký tự | Cơ chế bảo mật ẩn đầu vào mật khẩu của Linux khiến người mới tưởng bàn phím bị đơ. | Cứ paste hoặc gõ đúng mật khẩu rồi nhấn Enter bình thường. |

---

## Step-by-Step Solution

### 1. Chuẩn bị thư mục làm việc trên máy cục bộ
Mở Terminal trên máy cá nhân (Kali Linux), di chuyển vào thư mục bài tập:
```bash
cd ~/CTFLab/OverTheWire/Bandit/bandit27_28
mkdir -p repo_bandit27-git && cd repo_bandit27-git
```

### 2. Thực hiện sao chép (Clone) kho lưu trữ Git từ xa
Sử dụng lệnh `git clone` với URL định dạng cổng tùy chỉnh:
```bash
git clone ssh://bandit27-git@bandit.labs.overthewire.org:2220/home/bandit27-git/repo
```
Khi được yêu cầu nhập mật khẩu:
```text
bandit27-git@bandit.labs.overthewire.org's password:
```
Nhập mật khẩu của `bandit27`:
```text
STJLJBRRphMxKB392CT4iOr5CbzPU9ER
```
Kết quả tải về thành công:
```text
Cloning into 'repo'...
remote: Enumerating objects: 3, done.
remote: Counting objects: 100% (3/3), done.
remote: Compressing objects: 100% (2/2), done.
remote: Total 3 (delta 0), reused 0 (delta 0), pack-reused 0 (from 0)
Receiving objects: 100% (3/3), done.
```

### 3. Khảo sát tệp tin và trích xuất mật khẩu
Di chuyển vào thư mục `repo` vừa được tạo ra:
```bash
cd repo
ls -la
```
Kiểm tra nội dung tệp `README`:
```bash
cat README
```
Kết quả thu được:
```text
The password to the next level is: y8Yd2ssKcpHpud7UvOSOxwamRMzIGIeQ
```

---

## Why It Works
1. **Tính tương thích của Git qua giao thức SSH chuẩn hóa**: Git client cục bộ có khả năng đóng vai trò là một SSH client, tự động xác thực và tải cơ sở dữ liệu đối tượng từ tiến trình `git-upload-pack` của máy chủ.
2. **Lỗ hổng rò rỉ dữ liệu bản rõ trong kho lưu trữ (Plaintext Credential Leak)**: Mật khẩu của cấp độ tiếp theo được lưu trữ trực tiếp dưới dạng văn bản thô trong tệp `README` trên nhánh mặc định của kho lưu trữ, cho phép bất kỳ ai có quyền đọc kho mã nguồn đều trích xuất được thông tin xác thực.

---

## Final Result
- **Next User:** `bandit28`
- **Next Password:** `y8Yd2ssKcpHpud7UvOSOxwamRMzIGIeQ`

---

## What I Learned
- **Cú pháp Git SSH URL với cổng tùy chỉnh**: Nắm vững cấu trúc `ssh://user@host:port/path` và phân biệt rõ ràng với cờ `-p` của lệnh SSH truyền thống.
- **Nguyên lý hoạt động của `git clone`**: Hiểu được tiến trình đằng sau việc kéo các đối tượng Git về máy và giải nén ra Working Tree.
- **Nhận thức về an toàn thông tin trong quản trị mã nguồn (Secret Sprawl)**: Ý thức được sự nguy hiểm của việc commit thông tin đăng nhập, token, mật khẩu vào các tệp tin trong kho lưu trữ Git.
