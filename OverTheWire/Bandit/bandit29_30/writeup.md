# Writeup: Bandit Level 29 → Level 30

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit30`).
Ở cấp độ này, thử thách nâng cấp độ phức tạp của việc điều tra kho mã nguồn Git từ việc truy vết theo **chiều dọc thời gian (lịch sử commit)** sang điều tra theo **chiều ngang không gian (các nhánh song song - branches)**. Người chơi cần clone kho lưu trữ (`ssh://bandit29-git@bandit.labs.overthewire.org:2220/home/bandit29-git/repo`) về máy cá nhân bằng SSH trên cổng `2220`. Khi kiểm tra nhánh mặc định (`master`), tệp `README.md` thông báo `<no passwords in production!>`. Nhiệm vụ của ta là khảo sát toàn bộ các nhánh ẩn trên máy chủ từ xa để trích xuất mật khẩu của môi trường phát triển (`dev`).

---

## Ý Tưởng Cốt Lõi & Tư Duy Phá Án (The Detective Mindset)

### 1. Hiện trường vụ án & Manh mối ngữ cảnh (Context Clue)
Khi clone kho Git về và mở tệp `README.md`, ta bắt gặp thông tin:
```text
# Bandit Notes
Some notes for bandit30 of bandit.

## credentials

- username: bandit30
- password: <no passwords in production!>
```
Kiểm tra lịch sử commit của nhánh hiện tại (`git log --oneline` và `git show HEAD~1`), ta thấy ngay từ commit đầu tiên thì dòng mật khẩu này đã luôn là `<no passwords in production!>`. Không hề có mật khẩu nào bị xóa ở quá khứ của nhánh này như ở Level 28!

* **Manh mối đắt giá:** Hãy phân tích câu chữ: `<no passwords in production!>` (*Không có mật khẩu ở môi trường Production*).
* **Tư duy phá án:**
  * Trong quy trình phát triển phần mềm thực tế, dự án luôn chia thành nhiều môi trường:
    * **Production (Môi trường sản phẩm / Chạy thật):** Nơi khách hàng sử dụng, yêu cầu bảo mật tuyệt đối, thường tương ứng với nhánh chính `master` hoặc `main`.
    * **Development / Staging (Môi trường phát triển / Thử nghiệm):** Nơi các lập trình viên viết code và test tính năng, thường tương ứng với nhánh `dev` hoặc `development`.
  * Câu nói *"Không có mật khẩu ở Production"* ngầm khẳng định: **Mật khẩu đang nằm ở môi trường Development!**
  * Trong Git, để tách biệt giữa Production và Development, người ta dùng tính năng **Nhánh (Branches)**!

---

## Deep Dive: Phân Tích Toàn Bộ Kiến Thức Kỹ Thuật

### 1. Sự chuyển dịch không gian: Từ 1 chiều sang Đa nhánh (Multi-Branch DAG)
Ở Level 28, dự án là một đường thẳng duy nhất. Đến Level 29, cấu trúc Git thực sự đã rẽ nhánh:

```text
                                 [2dcc91e] ----------> [d36874c] (origin/dev)
                                (add gif2ascii)       (add data needed for dev)
                               /                      [password: jq9Dfg2rXsf...]
[b548c69] -------------> [a9c5d1c] (HEAD -> master, origin/master)
(initial commit)         (fix username)
[pass: <no pass in prod>]
```

* **Nhánh `master` (Production):** Dừng lại ở commit `a9c5d1c`, code sạch, không chứa mật khẩu.
* **Nhánh `dev` (Development):** Tách ra từ commit `a9c5d1c`, phát triển thêm 2 commit nữa (`2dcc91e` và `d36874c`), và tại commit `d36874c`, tác giả Morla Porla đã đưa mật khẩu thật vào để phục vụ thử nghiệm!

---

### 2. Phân biệt Nhánh cục bộ (Local) và Nhánh từ xa (Remote-Tracking)
Khi bạn chạy lệnh `git branch -a` (*-a: all*), Git in ra:
```text
* master
  remotes/origin/HEAD -> origin/master
  remotes/origin/dev
  remotes/origin/master
  remotes/origin/sploits-dev
```
* **Nhánh màu trắng/xanh (`master`):** Là nhánh cục bộ nằm trên máy tính của bạn.
* **Nhánh có tiền tố `remotes/origin/...`:** Là các nhánh nằm trên máy chủ từ xa (`origin`).
  * Khi bạn `git clone`, Git tải về toàn bộ dữ liệu của tất cả các nhánh, nhưng nó chỉ tự động tạo duy nhất một nhánh cục bộ là `master` để bạn làm việc.
  * Các nhánh còn lại (`origin/dev`, `origin/sploits-dev`) vẫn nằm sẵn trong máy bạn dưới dạng tham chiếu từ xa (**remote-tracking branches**).

---

### 3. Giải mã hiện tượng "Detached HEAD"
Khi bạn gõ lệnh:
```bash
git checkout remotes/origin/dev
```
Git đưa ra cảnh báo dài:
> `You are in 'detached HEAD' state... HEAD is now at d36874c add data needed for development`

* **Detached HEAD là gì?**
  * Bình thường, con trỏ `HEAD` (vị trí làm việc của bạn) sẽ bám vào một nhánh cục bộ: `HEAD -> master`. Khi bạn commit, nhánh đó tự động tiến lên.
  * Vì `origin/dev` là nhánh của máy chủ (chỉ đọc), Git không thể cho bạn bám vào một nhánh cục bộ nào cả. Git đành phải **tháo rời con trỏ HEAD ra khỏi nhánh** và cắm trực tiếp vào mã commit `d36874c`.
* **Ý nghĩa trong điều tra (Forensics):** Trạng thái này **hoàn toàn bình thường và an toàn**. Mục tiêu của chúng ta chỉ là đọc dữ liệu (read-only) để tìm mật khẩu, ta không cần commit code mới.

---

## Step-by-Step Solution: Cách Thực Hiện Chi Tiết

### Bước 1: Sao chép kho Git về máy cá nhân
Mở Terminal trên Kali Linux:
```bash
cd ~/CTFLab/OverTheWire/Bandit/bandit29_30
git clone ssh://bandit29-git@bandit.labs.overthewire.org:2220/home/bandit29-git/repo
```
* **Mật khẩu của `bandit29`:** `Em7eGtqaMySwNFjCpwzzHhLhospOcdt0`

---

### Bước 2: Khảo sát hiện trường nhánh mặc định (`master`)
```bash
cd repo
cat README.md
```
Nội dung hiển thị:
```text
# Bandit Notes
Some notes for bandit30 of bandit.

## credentials

- username: bandit30
- password: <no passwords in production!>
```
Kiểm tra lịch sử nhánh `master`:
```bash
git log --oneline
```
Chỉ có 2 commit (`a9c5d1c` và `b548c69`), cả 2 đều không chứa mật khẩu.

---

### Bước 3: Rà soát toàn bộ các nhánh ẩn trong kho
Sử dụng cờ `-a` để hiển thị tất cả các nhánh:
```bash
git branch -a
```
Kết quả hiển thị:
```text
* master
  remotes/origin/HEAD -> origin/master
  remotes/origin/dev
  remotes/origin/master
  remotes/origin/sploits-dev
```
Phát hiện nhánh phát triển của máy chủ: **`remotes/origin/dev`**.

---

### Bước 4: Khảo sát nhánh `origin/dev` và trích xuất mật khẩu

#### 👉 Cách 1: Chuyển sang nhánh `origin/dev` (Trực quan nhất)
Chuyển con trỏ làm việc sang nhánh từ xa:
```bash
git checkout remotes/origin/dev
```
Xem chi tiết commit mới nhất của nhánh này:
```bash
git show
```
Kết quả in ra sự khác biệt (diff):
```diff
commit d36874ce7e88201c326bb596ba47a4cd063a023e (HEAD, origin/dev)
Author: Morla Porla <morla@overthewire.org>
Date:   Wed Jun 24 14:59:08 2026 +0000

    add data needed for development

diff --git a/README.md b/README.md
index 1af21d3..d395d04 100644
--- a/README.md
+++ b/README.md
@@ -4,5 +4,5 @@ Some notes for bandit30 of bandit.
 ## credentials

 - username: bandit30
-- password: <no passwords in production!>
+- password: jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX
```
👉 Mật khẩu của `bandit30` chính là: `jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX`.

#### 👉 Cách 2: Soi trực tiếp từ xa mà không cần chuyển nhánh
Nếu đang đứng ở `master`, bạn có thể soi thẳng nội dung file `README.md` trên nhánh `origin/dev`:
```bash
git show origin/dev:README.md
```
Kết quả in thẳng ra màn hình:
```text
# Bandit Notes
Some notes for bandit30 of bandit.

## credentials

- username: bandit30
- password: jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX
```

---

### Bước 5: Xác thực đăng nhập vào cấp độ tiếp theo
Sử dụng SSH để đăng nhập vào tài khoản `bandit30`:
```bash
ssh bandit30@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu:
```text
jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX
```
Đăng nhập thành công với dấu nhắc lệnh `bandit30@bandit:~$`.

---

## Common Pitfalls: Các Lỗi Thực Tế Đã Gặp Phải

| STT | Lỗi gặp phải | Nguyên nhân gốc rễ | Cách khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Bị kẹt ở `cat README.md` thấy `<no passwords in production!>` rồi bỏ cuộc | Không để ý manh mối từ chữ "production", lầm tưởng kho Git chỉ có một nhánh duy nhất. | Mở rộng phạm vi khảo sát sang các nhánh khác bằng lệnh `git branch -a`. |
| **2** | Tạo nhánh `dev` nhưng vẫn thấy code cũ của `master` | Gõ `git branch dev` hoặc `git checkout -b dev` khi đang đứng ở `master` sẽ tạo một nhánh `dev` cục bộ rỗng kế thừa từ `master` thay vì lấy nhánh của máy chủ. | Checkout trực tiếp vào nhánh remote: `git checkout remotes/origin/dev` hoặc `git show origin/dev:README.md`. |
| **3** | Hoang mang khi thấy thông báo `detached HEAD state` | Nghĩ rằng mình làm hỏng kho Git hoặc gặp lỗi hệ thống. | Hiểu rằng detached HEAD chỉ là trạng thái con trỏ tạm thời tách khỏi tên nhánh để bạn đọc commit tĩnh (read-only), hoàn toàn vô hại trong CTF. |
| **4** | Quên cổng `:2220` khi clone | Git mặc định dùng cổng SSH 22 thay vì cổng tùy chỉnh của Bandit. | Thêm `:2220` ngay sau tên miền: `ssh://...overthewire.org:2220/...`. |

---

## Bandit 29 → 30 Dạy Cho Chúng Ta Phải Hiểu Những Gì?

### 1. Về Kỹ thuật Git (Technical Skills):
* **Bản chất của Nhánh (Branching Model):** Hiểu rằng Git không chỉ là một dòng thời gian đơn lẻ mà là một đồ thị nhiều nhánh rẽ song song. Mỗi nhánh là một dòng đời độc lập.
* **Cơ chế Remote Branches:** Hiểu sự khác biệt giữa nhánh cục bộ (local) và nhánh tham chiếu từ xa (`origin/*`). Khi `git clone`, ta tải về toàn bộ các nhánh nhưng Git chỉ hiển thị nhánh mặc định.
* **Kỹ năng Reconnaissance trên kho Git:** Thành thạo bộ đôi lệnh trinh sát:
  * `git branch -a`: Liệt kê mọi ngóc ngách của các nhánh.
  * `git log --graph --oneline --all`: Vẽ toàn bộ cây phả hệ đa nhánh dưới dạng đồ thị trực quan.

### 2. Về An toàn Thông tin & DevSecOps (Security Lessons):
* **Sai lầm tâm lý "Nhánh phụ thì không ai thấy":** 
  * Đây là lỗi cực kỳ phổ biến của các lập trình viên: Họ rất cẩn thận giữ cho nhánh `master` sạch sẽ không có mật khẩu. Nhưng trên nhánh `dev`, `test`, `feature`, họ lại thoải mái hardcode mật khẩu, token thật để test cho tiện vì nghĩ rằng *"nhánh này chỉ mình và team nội bộ dùng, đâu ai để ý"*.
* **Bài học an toàn thực tế:**
  * Khi một kho Git bị công khai (Public) hoặc bị lộ mã nguồn, **toàn bộ các nhánh (`dev`, `staging`, `feature`) đều bị tải về**.
  * Các công cụ quét tự động của hacker (`trufflehog`, `gitleaks`) luôn rà soát **100% tất cả các nhánh** chứ không bao giờ chỉ dừng lại ở nhánh `master`.
  * **Quy tắc vàng:** Tuyệt đối không lưu trữ thông tin nhạy cảm ở BẤT KỲ NHÁNH NÀO trong kho lưu trữ Git!

---

## Final Result
- **Next User:** `bandit30`
- **Next Password:** `jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX`
