# Writeup: Bandit Level 28 → Level 29

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit29`).
Ở cấp độ này, thử thách yêu cầu người chơi sao chép (clone) kho lưu trữ mã nguồn Git từ xa (`ssh://bandit28-git@bandit.labs.overthewire.org:2220/home/bandit28-git/repo`) về máy cá nhân qua SSH cổng `2220`. Khi kiểm tra tệp `README.md` ở trạng thái hiện tại, mật khẩu đã bị che giấu thành chuỗi `xxxxxxxxxx`. Nhiệm vụ của ta là vận dụng tư duy điều tra mã nguồn (Git Forensics) để tìm lại mật khẩu gốc từng được lưu trong lịch sử Git.

---

## Ý Tưởng Cốt Lõi & Tư Duy Phá Án (The Detective Mindset)

### 1. Hiện trường vụ án: Manh mối đằng sau chuỗi `xxxxxxxxxx`
Khi vừa clone repo về và mở file `README.md`, ta thấy:
```text
username: bandit29
password: xxxxxxxxxx
```
* **Phản xạ thông thường:** Nghĩ rằng mật khẩu đã bị xóa mất và không còn cách nào đọc được.
* **Tư duy của chuyên gia An toàn Thông tin:**
  * Chuỗi `xxxxxxxxxx` không thể tự nhiên sinh ra. Chắc chắn đã có người mở file này lên và gõ đè các chữ `x` vào.
  * Câu hỏi mấu chốt đặt ra: **"Trước khi người đó gõ đè `xxxxxxxxxx`, nội dung ban đầu ở vị trí đó là gì?"**

### 2. Nguyên lý phá án: Git là "Cỗ máy thời gian bất biến"
* Trong các phần mềm như Word hay Notepad, khi bạn lưu đè nội dung mới, nội dung cũ sẽ biến mất.
* **Nhưng Git thì hoàn toàn ngược lại:** Git lưu trữ mọi mốc lịch sử dưới dạng các bản chụp toàn cảnh (**snapshots**) bất biến (**immutable**).
* Khi ai đó sửa file và tạo commit mới, Git chỉ thêm một trang mới vào cuốn album ảnh chứ **không bao giờ xóa đi những trang ảnh cũ trong quá khứ**.
* Do đó: Chỉ cần ta "lật lại album ảnh cũ" của Git là sẽ bắt quả tang được nội dung mật khẩu trước khi bị che!

---

## Deep Dive: Phân Tích Kỹ Thuật & Dòng Thời Gian Lịch Sử

### 1. Phân tích cuốn nhật ký lịch sử (`git log --oneline`)
Bằng cách mở danh sách các mốc lưu trữ trong kho Git, ta thấy toàn bộ câu chuyện diễn ra qua 3 đời commit:

```text
83d7740 (HEAD -> master) fix info leak    <-- Mốc 3: Nhận ra bị lộ, vội sửa thành xxxxxxxxxx
13bbc4d add missing data                  <-- Mốc 2: Điền mật khẩu thật vào file!
f3334fb initial commit of README.md       <-- Mốc 1: Tạo khung file ban đầu (chứa chữ <TBD>)
```

* **Manh mối then chốt:** Commit mới nhất (`83d7740`) có lời nhắn là `"fix info leak"` (*sửa lỗi lộ thông tin*). 
* Điều này chứng minh 100%: **Ở commit ngay trước nó (`13bbc4d`), thông tin nhạy cảm (mật khẩu) đã thực sự bị lộ!**

---

### 2. Khảo sát tệp tin qua từng mốc thời gian (`HEAD~N`)

Git cung cấp toán tử `HEAD~N` để lùi lại `N` bước về quá khứ:

```text
[f3334fb] (HEAD~2)             [13bbc4d] (HEAD~1)             [83d7740] (HEAD)
Ben Dover tạo file       --->  Morla điền pass thật     --->  Morla sửa thành xxxxxxxxxx
(password: <TBD>)              (password: Em7eGtqa...)        (password: xxxxxxxxxx)
```

1. **Tại `HEAD~2` (`git show HEAD~2:README.md`):** Tác giả Ben Dover tạo khung tài liệu, để tạm `password: <TBD>`.
2. **Tại `HEAD~1` (`git show HEAD~1:README.md`):** Tác giả Morla Porla bổ sung dữ liệu, điền mật khẩu thật: `Em7eGtqaMySwNFjCpwzzHhLhospOcdt0`.
3. **Tại `HEAD` (`cat README.md`):** Morla vội vã sửa thành `password: xxxxxxxxxx`.
4. **Tại `HEAD~3` (`git show HEAD~3:README.md`):** Báo lỗi `fatal: invalid object name` vì kho Git này chỉ có đúng 3 commit, không có mốc thứ 4.

---

## Cách Thực Hiện Chi Tiết (Step-by-Step Execution)

### Bước 1: Sao chép (Clone) kho lưu trữ về máy cá nhân
Mở Terminal trên Kali Linux và tải kho Git qua SSH trên cổng `2220`:
```bash
cd ~/CTFLab/OverTheWire/Bandit/bandit28_29
git clone ssh://bandit28-git@bandit.labs.overthewire.org:2220/home/bandit28-git/repo
```
* **Mật khẩu của `bandit28`:** `y8Yd2ssKcpHpud7UvOSOxwamRMzIGIeQ`

---

### Bước 2: Kiểm tra thư mục làm việc hiện tại
```bash
cd repo
ls -la
cat README.md
```
Kết quả hiển thị:
```text
# Bandit Notes
Some notes for level29 of bandit.

## credentials

- username: bandit29
- password: xxxxxxxxxx
```
Xác nhận mật khẩu ở commit hiện tại đã bị che bằng `xxxxxxxxxx`.

---

### Bước 3: Khôi phục mật khẩu từ lịch sử Git

Bạn có thể áp dụng 1 trong 2 phương pháp sau để lấy mật khẩu:

#### 👉 Phương pháp 1: Đọc Git Diff (`git show`) — Nhanh nhất
Gõ lệnh xem chi tiết commit mới nhất:
```bash
git show
```
Kết quả in ra sự khác biệt (diff):
```diff
commit 83d77407b76c9f86ac4e691a47618641c9d527ba (HEAD -> master, origin/master, origin/HEAD)
Author: Morla Porla <morla@overthewire.org>
Date:   Wed Jun 24 14:59:06 2026 +0000

    fix info leak

diff --git a/README.md b/README.md
index 42331d9..5c6457b 100644
--- a/README.md
+++ b/README.md
@@ -4,5 +4,5 @@ Some notes for level29 of bandit.
 ## credentials

 - username: bandit29
-- password: Em7eGtqaMySwNFjCpwzzHhLhospOcdt0
+- password: xxxxxxxxxx
```
* **Dấu `-` (màu đỏ):** Là dòng chữ bị xóa bỏ khỏi commit trước đó.
* **Dấu `+` (màu xanh):** Là dòng chữ mới được thêm vào.
* 👉 Mật khẩu thật chính là dòng bị xóa: `Em7eGtqaMySwNFjCpwzzHhLhospOcdt0`.

#### 👉 Phương pháp 2: Mở trực tiếp file ở commit quá khứ (`HEAD~1`)
Liệt kê lịch sử để xác định vị trí commit:
```bash
git log --oneline
```
Yêu cầu Git in ra nội dung file `README.md` tại mốc commit ngay trước đó:
```bash
git show HEAD~1:README.md
```
Kết quả in ra nguyên văn tệp tin trong quá khứ:
```text
# Bandit Notes
Some notes for level29 of bandit.

## credentials

- username: bandit29
- password: Em7eGtqaMySwNFjCpwzzHhLhospOcdt0
```

---

### Bước 4: Kiểm chứng đăng nhập vào cấp độ tiếp theo
Dùng SSH kết nối với tài khoản `bandit29`:
```bash
ssh bandit29@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu vừa tìm được:
```text
Em7eGtqaMySwNFjCpwzzHhLhospOcdt0
```
Đăng nhập thành công vào tài khoản `bandit29@bandit:~$`.

---

## Common Pitfalls: Các Lỗi Thực Tế Đã Gặp Phải

| STT | Lỗi gặp phải | Nguyên nhân gốc rễ | Cách khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Mở file thấy `xxxxxxxxxx` rồi tưởng bế tắc | Lầm tưởng Git giống Word/Notepad, nghĩ rằng file bị sửa là dữ liệu cũ đã mất vĩnh viễn. | Dùng `git log` và `git show` để tra cứu lại lịch sử các commit trước đó. |
| **2** | Đọc nhầm dòng `+` thay vì dòng `-` trong diff | Chưa hiểu định dạng Unified Diff: dấu `+` là nội dung mới đưa vào (`xxxxxxxxxx`), còn dấu `-` mới là nội dung ban đầu bị xóa đi. | Lấy giá trị ở dòng có tiền tố dấu trừ `-`. |
| **3** | Gõ `git show HEAD~3` bị lỗi `invalid object name` | Cố gắng lùi về quá khứ sâu hơn số lượng commit thực tế đang có trong kho (kho chỉ có 3 commit). | Luôn chạy `git log --oneline` trước để đếm số lượng commit. |
| **4** | Quên cổng `:2220` khi clone repo | Git mặc định dùng cổng SSH 22 thay vì cổng 2220 của game Bandit. | Ghi cổng liền sau tên miền: `bandit.labs.overthewire.org:2220`. |

---

## Bandit 28 → 29 Giúp Chúng Ta Học Được Những Gì?

### 1. Về mặt Kỹ thuật Git (Technical Skills):
* **Tính bất biến của Git (Immutability):** Hiểu rằng mọi commit đã tạo đều trở thành một đối tượng vĩnh cửu trong `.git/objects/`. Không một commit mới nào có thể tự động xóa đi dữ liệu của commit cũ.
* **Kỹ năng đọc Unified Diff:** Phân biệt chính xác giữa dòng bị xóa (`-`) và dòng thêm mới (`+`).
* **Cú pháp du hành thời gian (`HEAD~N:<file>`):** Khả năng trích xuất nội dung của bất kỳ tệp tin nào ở bất kỳ thời điểm nào trong quá khứ mà không cần checkout hay sửa đổi thư mục làm việc hiện tại.

### 2. Về mặt An toàn Thông tin & DevSecOps (Security Mindset):
* **Lỗ hổng rò rỉ mã bí mật (Git Secret Leakage):** Đây là một trong những lỗi bảo mật phổ biến nhất trên thế giới. Các lập trình viên thường vô tình commit API Key, mật khẩu database lên GitHub, sau đó chỉ sửa file rồi commit đè lên mà không biết rằng lịch sử Git vẫn phơi bày toàn bộ secret.
* **Nguyên tắc ứng phó sự cố lộ secret (Revoke & Rotate):** Khi một mật khẩu hay token đã lỡ bị commit lên kho Git công khai:
  * **Hành động SAI:** Chỉ sửa file thành `xxxxxx` hoặc xóa file rồi commit lại (như Morla đã làm trong bài này).
  * **Hành động ĐÚNG:** Coi như secret đó đã bị lộ 100%. Phải **hủy bỏ (Revoke)** secret đó trên hệ thống và **tạo mới (Rotate)** một secret hoàn toàn khác ngay lập tức!

---

## Final Result
- **Next User:** `bandit29`
- **Next Password:** `Em7eGtqaMySwNFjCpwzzHhLhospOcdt0`
