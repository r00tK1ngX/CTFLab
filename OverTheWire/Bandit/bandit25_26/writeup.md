# Writeup: Bandit Level 25 → Level 26

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit26`).
Người dùng `bandit26` không sử dụng shell đăng nhập thông thường (`/bin/bash`) mà bị gán một chương trình shell đặc biệt trong `/etc/passwd`. Cần tìm hiểu chương trình đó là gì, phân tích cơ chế hoạt động và áp dụng kỹ thuật vượt ngục shell giới hạn (Restricted Shell Escape) để chiếm quyền điều khiển shell tương tác và đọc mật khẩu của `bandit26`.

---

## Deep Dive: Phân Tích Toàn Bộ Kiến Thức & Câu Hỏi Cốt Lõi

### 1. Khái niệm Restricted Shell & Login Shell trong `/etc/passwd`
Khi khảo sát file `/etc/passwd`:
```text
bandit26:x:11026:11026:bandit level 26:/home/bandit26:/usr/bin/showtext
```
- **Cột thứ 7 (Login Shell)**: Quy định chương trình sẽ được SSH Daemon tự động khởi chạy ngay khi người dùng xác thực thành công. Với `bandit26`, chương trình này là `/usr/bin/showtext` thay vì `/bin/bash`.
- **Tại sao các kỹ thuật truyền lệnh SSH từ xa (như bài 18) bị vô hiệu hóa?**
  - Ở bài 18, shell mặc định vẫn là `/bin/bash` nên khi truyền lệnh từ xa (`ssh ... "ls -la"`), SSH sẽ chuyển lệnh đó cho Bash thực thi.
  - Ở bài 26, SSH Daemon trao toàn quyền điều khiển phiên cho file thực thi `/usr/bin/showtext`. Chương trình này không hỗ trợ nhận tham số từ môi trường bên ngoài, do đó mọi lệnh gõ kèm phía sau SSH đều bị phớt lờ hoàn toàn.

---

### 2. Giải phẫu mã nguồn `/usr/bin/showtext`
Nội dung của file kịch bản:
```bash
#!/bin/sh

export TERM=linux

exec more ~/text.txt
exit 0
```
- **Từ khóa `exec` (Process Replacement)**: Thay thế hoàn toàn tiến trình shell hiện tại bằng chương trình `more`. Đặc tính sống còn: Khi tiến trình `more` kết thúc, tiến trình đăng nhập của phiên SSH cũng lập tức bị hủy bỏ (terminate) theo.
- **File `~/text.txt`**: Chỉ là một đoạn ký tự vẽ chữ nghệ thuật (ASCII art) ngắn gồm đúng 6 dòng chữ.

---

### 3. Phân tích chuyên sâu: Cơ chế hoạt động của lệnh `more` (Mấu chốt của thử thách)

#### 3.1. Lệnh `more` là gì và tại sao nó ra đời?
- **Vấn đề của `cat`**: Lệnh `cat` (*concatenate*) có nhiệm vụ xuất toàn bộ dữ liệu ra màn hình trong một luồng liên tục. Khi mở một tệp tin dài hàng trăm dòng, `cat` in tất cả chỉ trong tích tắc, màn hình bị cuộn vụt qua và người dùng chỉ nhìn thấy vài dòng cuối cùng.
- **Sự ra đời của Pager (Trình phân trang)**: Để giúp người dùng đọc tài liệu dài một cách thoải mái, Unix phát triển các công cụ phân trang như `more` (và sau này là `less`).
- **Nhiệm vụ của `more`**: Đọc nội dung tệp tin, tự động chia nhỏ thành từng trang vừa vặn với màn hình hiển thị, hiển thị trang đầu tiên rồi tạm dừng để chờ người dùng đọc xong mới lật sang trang tiếp theo.

#### 3.2. Cách `more` nhận diện kích thước màn hình Terminal
Làm thế nào `more` biết được màn hình của bạn hiển thị được bao nhiêu dòng chữ để chia trang?
- `more` giao tiếp trực tiếp với thiết bị đầu cuối ảo (**PTY - Pseudo Terminal**) thông qua lời gọi hệ thống (system call):
  ```c
  ioctl(STDOUT_FILENO, TIOCGWINSZ, &ws);
  ```
- Cấu trúc `winsize` (`ws`) trả về 2 thông số phần cứng cốt lõi:
  - `ws_row`: Số hàng hiển thị của màn hình (chiều cao cửa sổ Terminal).
  - `ws_col`: Số cột hiển thị của màn hình (chiều rộng cửa sổ Terminal).
- Nếu cửa sổ của bạn đang có kích thước chuẩn 80 cột và 24 dòng, thì `ws_row = 24`.

#### 3.3. Thuật toán phân nhánh của `more`: "Khi nào thoát và khi nào dừng?"
Đây là nguyên lý kỹ thuật cốt lõi giải thích toàn bộ hiện tượng trong bài toán:
- **Nhánh 1: Số dòng của tệp <= `ws_row` (Tệp ngắn hơn hoặc bằng chiều cao màn hình)**
  - `more` so sánh và phát hiện: Toàn bộ nội dung tệp tin đã hiển thị trọn vẹn 100% trên trang đầu tiên của màn hình.
  - Triết lý thiết kế của Unix: *"Không giữ chân người dùng khi nội dung đã hiển thị hết"*. Do đó, `more` coi như nhiệm vụ hoàn tất và **tự động gọi exit(0) để thoát tiến trình ngay lập tức**!
- **Nhánh 2: Số dòng của tệp > `ws_row` (Tệp dài hơn chiều cao màn hình)**
  - `more` chỉ in ra `ws_row - 1` dòng chữ đầu tiên.
  - Ở dòng cuối cùng dưới đáy màn hình, nó in thanh điều hướng: `--More--(xx%)` (với `xx%` là phần trăm nội dung đã đọc).
  - Lúc này, `more` chuyển Terminal sang chế độ nhập thô (**Raw Mode**) và rơi vào trạng thái tạm dừng (**Blocking / Sleep**), đứng im chờ người dùng bấm phím điều khiển từ bàn phím.

#### 3.4. "Cạm bẫy" thiết kế trong bài toán: Sự kết hợp giữa `exec` và tệp 6 dòng
Ban tổ chức OverTheWire đã tạo ra một cái bẫy hoàn hảo bằng sự phối hợp của 3 yếu tố:
1. **File `~/text.txt` chỉ dài đúng 6 dòng chữ.**
2. **Cửa sổ Terminal thông thường của người chơi cao từ 24 đến 40 dòng.**
3. Khi bạn SSH vào máy chủ:
   - Hệ thống đo `ws_row = 24`.
   - File `text.txt` có 6 dòng <= 24 dòng.
   - `more` in 6 dòng ra và **thoát ngay lập tức (exit 0)**!
4. Mà trong script `/usr/bin/showtext`, lệnh được gọi là:
   ```bash
   exec more ~/text.txt
   ```
   Từ khóa `exec` đã thay thế tiến trình shell đăng nhập bằng tiến trình `more`. Khi `more` thoát, tiến trình shell chính cũng kết thúc theo dẫn đến máy chủ SSH lập tức gửi thông báo `Connection closed` và đóng kết nối!
   Người chơi chưa kịp làm gì thì đã bị "đá văng" khỏi hệ thống chỉ sau 0.1 giây.

#### 3.5. Kỹ thuật "Khắc chế": Ép `more` phải dừng lại bằng cách bóp nghẹt PTY
Để vô hiệu hóa cơ chế tự thoát của `more`, ta bắt buộc phải đảo ngược điều kiện kích thước:
958\text{Chiều cao màn hình (ws_row)} < \text{Số dòng của file text.txt (6 dòng)}958
- Khi ta dùng chuột kéo mép cửa sổ Terminal co dẹp lại chỉ còn **3 hoặc 4 dòng chữ**:
  - Trình giả lập PTY gửi tín hiệu cập nhật: `ws_row = 4`.
  - Tệp `text.txt` có 6 dòng > 4 dòng.
  - Màn hình không thể chứa hết file! `more` rơi vào **Nhánh 2**: buộc phải in 3 dòng đầu, dừng lại ở dòng cuối và hiển thị dòng chữ `--More--(50%)`!
  - Và vì `more` chưa thoát, tiến trình shell chưa bị kết thúc $\rightarrow$ **kết nối SSH được giữ lại hoàn toàn!**
- **Vì sao lệnh `stty rows 4` không có tác dụng trên terminal đồ họa (GUI)?**
  - Lệnh `stty rows 4` chỉ thay đổi thông số cục bộ trong bộ nhớ shell tạm thời.
  - Khi bạn chạy lệnh `ssh`, ứng dụng Terminal đồ họa (như Terminal trên Kali Linux, Windows Terminal) sẽ tự động đo lại khung cửa sổ đồ họa thực tế (vốn vẫn to) và gửi gói tin SSH `pty-req` đè lên thông số của `stty`. Do đó máy chủ từ xa vẫn nhận diện cửa sổ to và thoát `more`.
  - **Chỉ có thao tác vật lý (dùng chuột kéo co nhỏ cửa sổ)** mới thực sự thay đổi kích thước khung hình đồ họa và gửi đúng `ws_row = 4` lên máy chủ.

#### 3.6. Các phím tương tác trong `more` và "Cửa thoát hiểm" phím `v`
Khi `more` đang ở trạng thái dừng (`--More--`):
- Phím `Enter`: Cuộn xuống thêm đúng 1 dòng.
- Phím `Space` (Phím cách): Cuộn xuống 1 trang tiếp theo.
  *(Cảnh báo: Nếu người chơi ấn Enter hoặc Space, `more` cuộn đến dòng thứ 6 là hết file $\rightarrow$ nó sẽ lại tự thoát và ngắt SSH!)*
- Phím `q`: Thoát chương trình (dẫn đến ngắt SSH).
- **Phím `v` (Visual Editor) — Lỗ hổng thoát hiểm**:
  - Theo tài liệu POSIX của lệnh `more`, phím `v` có chức năng: *"Start up an editor at current line of current file"*.
  - `more` sẽ tự động tạm dừng chính nó và khởi chạy trình soạn thảo trực quan mặc định của hệ thống (mặc định là `vi` hoặc `vim`) để mở tệp tin hiện tại.
  - Lúc này, quyền kiểm soát toàn bộ phiên làm việc được chuyển giao từ `more` sang `vi`, mở đường cho việc bẻ khóa shell hoàn chỉnh!

---

### 4. Kỹ thuật bẻ khóa Shell từ bên trong `vi`
Sau khi đã lọt vào bên trong trình soạn thảo `vi` bằng phím `v`:
- Tiến trình `vi` kế thừa quyền sở hữu của người dùng hiện tại: **`bandit26`**.
- Trong `vi`, người dùng có thể thực thi lệnh shell bằng cú pháp `:!command` hoặc triệu hồi một shell con bằng lệnh `:shell`.
- **Cạm bẫy trong `vi`**: Mặc định, `vi` sử dụng biến môi trường nội bộ `shell` được lấy từ login shell của người dùng trong `/etc/passwd` (tức `/usr/bin/showtext`). Nếu bạn gõ ngay `:shell` hoặc `:!sh`, `vi` sẽ lại gọi lại `/usr/bin/showtext` và bạn lại bị văng ra!
- **Giải pháp bẻ khóa 2 bước**:
  1. Gán lại biến shell nội bộ của `vi` trỏ về Bash:
     ```text
     :set shell=/bin/bash
     ```
  2. Triệu hồi phiên shell tương tác:
     ```text
     :shell
     ```
- Kết quả: `vi` tạo ra một tiến trình con thực thi `/bin/bash` hoàn chỉnh, trao cho bạn quyền điều khiển terminal tự do dưới danh nghĩa `bandit26`!

---

## Common Pitfalls: Các Lỗi Thực Tế Đã Gặp Phải

| STT | Lỗi gặp phải | Nguyên nhân gốc rễ | Cách khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Truyền lệnh từ xa qua SSH (`ssh ... "ls"`) bị văng ra | Shell mặc định là file thực thi riêng không nhận tham số, khác với shell Bash ở bài 18. | Không truyền lệnh kèm SSH mà phải để phiên chạy vào giao diện của `showtext`. |
| **2** | Gõ `stty rows 4` nhưng SSH vẫn bị ngắt | Terminal đồ họa tự động đồng bộ kích thước khung cửa sổ thật (vốn vẫn to) lên máy chủ SSH. | Dùng chuột kéo mép cửa sổ Terminal co dẹp lại thật sự (chỉ cao 3-4 dòng). |
| **3** | Bấm phím cách (Space) hoặc Enter khi thấy `--More--` | Thao tác cuộn tiếp làm `more` đọc hết 6 dòng và tự động thoát kết nối SSH. | Giữ nguyên trạng thái dừng, bấm ngay phím `v` để mở `vi`. |
| **4** | Gọi `:shell` nhưng bị văng ra lại | `vi` gọi lại shell mặc định `/usr/bin/showtext` thay vì Bash. | Chạy lệnh `:set shell=/bin/bash` trước khi gõ `:shell`. |

---

## Step-by-Step Solution: Các Bước Thực Hiện Chi Tiết

### 1. Khảo sát cấu hình shell của `bandit26` từ `bandit25`
Đăng nhập vào tài khoản `bandit25` và kiểm tra `/etc/passwd`:
```bash
grep bandit26 /etc/passwd
```
Kết quả:
```text
bandit26:x:11026:11026:bandit level 26:/home/bandit26:/usr/bin/showtext
```

Đọc nội dung của file shell `/usr/bin/showtext`:
```bash
cat /usr/bin/showtext
```
Xác định script sử dụng `exec more ~/text.txt`.

### 2. Thu nhỏ khung nhìn Terminal và kết nối SSH
- Dùng chuột kéo cạnh dưới của cửa sổ Terminal lên trên, thu hẹp chiều cao chỉ còn khoảng **3 đến 4 dòng chữ**.
- Chạy lệnh kết nối SSH bằng khóa `bandit26.sshkey`:
```bash
ssh -i ./ssh_key_bandit26 bandit26@bandit.labs.overthewire.org -p 2220
```

### 3. Giữ chân `more` và nhảy vào trình soạn thảo `vi`
Do kích thước màn hình nhỏ hơn độ dài file văn bản (4 dòng < 6 dòng), tiến trình `more` bị chặn lại ở cuối trang. Lúc này, gõ phím:
```text
v
```
Màn hình lập tức chuyển đổi sang giao diện soạn thảo của `vi`.

### 4. Bẻ khóa shell và đọc mật khẩu
Trong giao diện `vi`:
1. Nhấn phím `Esc` để đảm bảo ở chế độ lệnh Normal Mode.
2. Cấu hình shell thực thi cho `vi`:
   ```text
   :set shell=/bin/bash
   ```
3. Triệu hồi shell Bash tương tác:
   ```text
   :shell
   ```
4. Sau khi vào được shell Bash của `bandit26`, kéo to cửa sổ Terminal ra bình thường và đọc mật khẩu:
   ```bash
   cat /etc/bandit_pass/bandit26
   ```
   Kết quả nhận được:
   ```text
   jHdv2ELQhT22BkprMNDjybZDAkw1zeBJ
   ```

---

## Why It Works
1. **Khai thác hành vi hiển thị của Pager (`more`)**: `more` phụ thuộc vào tín hiệu kích thước màn hình để quyết định phân trang hay thoát. Bằng cách ép chiều cao màn hình nhỏ hơn nội dung hiển thị, ta buộc tiến trình phải tạm dừng và kích hoạt cơ chế nhận phím tương tác.
2. **Tính năng thoát khỏi ngữ cảnh (Context Breakout via Visual Editor)**: Trình phân trang `more` tích hợp sẵn tính năng chỉnh sửa bằng `vi`. Việc kích hoạt `vi` mở ra một ngữ cảnh ứng dụng phức tạp hơn rất nhiều, phá vỡ môi trường giới hạn ban đầu.
3. **Cơ chế Spawn Shell của trình soạn thảo**: Các trình soạn thảo như `vi`, `vim`, `nano` được thiết kế để có thể tương tác với hệ thống. Việc gán lại biến `shell=/bin/bash` cho phép ta vượt qua cấu hình shell mặc định trong `/etc/passwd` và sở hữu một shell hoàn chỉnh.

---

## Final Result
- **Next User:** `bandit26`
- **Next Password:** `jHdv2ELQhT22BkprMNDjybZDAkw1zeBJ`

---

## What I Learned
- **Hiểu sâu về Login Shell trong `/etc/passwd`**: Trường thứ 7 quy định chương trình khởi động của phiên SSH, giải thích vì sao kỹ thuật vượt ngục phụ thuộc vào bản chất của từng loại shell.
- **Nguyên lý PTY (Pseudo-Terminal) Geometry**: Hiểu cách các chương trình dòng lệnh giao tiếp với kích thước cửa sổ của hệ điều hành thông qua cấu trúc hàng/cột (`ioctl TIOCGWINSZ`).
- **Kỹ thuật Breakout khỏi Pager và Editor (GTFOBins)**: Nắm vững chuỗi khai thác kinh điển: `more` → `vi` → `/bin/bash` để thoát khỏi các môi trường Restricted Shell (rbash, custom shell).
- **Kiểm soát biến môi trường nội bộ trong `vi`**: Cách dùng `:set shell` để định tuyến lại bộ thông dịch lệnh trước khi triệu hồi shell tương tác.
