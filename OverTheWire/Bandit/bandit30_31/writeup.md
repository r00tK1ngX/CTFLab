# Writeup: Bandit Level 30 → Level 31

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit31`).
Ở cấp độ này, thử thách đưa ta đến cấu trúc lưu trữ thứ ba của Git: **Thẻ đánh dấu (Git Tags)** và cơ sở dữ liệu đối tượng cấp thấp (**Git Object Database / Blobs**). Người chơi cần clone kho lưu trữ (`ssh://bandit30-git@bandit.labs.overthewire.org:2220/home/bandit30-git/repo`) về máy cá nhân bằng SSH trên cổng `2220`. Sau khi kiểm tra toàn bộ commit và nhánh, phát hiện tệp `README.md` chỉ là một tệp rác. Nhiệm vụ của ta là điều tra các thẻ (tags) và trích xuất dữ liệu nhạy cảm được ghim bên trong đối tượng Blob bí mật.

---

## Ý Tưởng Cốt Lõi & Tư Duy Phá Án (The Detective Mindset)

### 1. Hiện trường vụ án: Bế tắc trên cả Trục Thời Gian lẫn Trục Không Gian
Khi clone kho Git về và thực hiện các bước trinh sát tiêu chuẩn của Level 28 và Level 29:
* `cat README.md`: `just an epmty file... muahaha` (Tệp rác đánh lừa).
* `git log --oneline`: Chỉ có duy nhất 1 commit ban đầu (`8f2cf5b`), không có lịch sử commit cũ để lùi lại.
* `git branch -a`: Chỉ có duy nhất nhánh `master`, không hề có nhánh phụ `dev` nào.

### 2. Tư duy mở rộng: Chiều thứ 3 của Git — Thẻ đánh dấu (Tags)
* Khi một bí mật không nằm trong **Lịch sử Commit** và cũng không nằm trong **Nhánh phụ**, Git vẫn còn một cơ chế lưu trữ độc lập thứ ba: **Git Tags**.
* **Nguyên lý:** Tag trong Git đóng vai trò như một chiếc kẹp ghim cố định. Thông thường Tag dùng để ghim vào commit phát hành (như `v1.0`), nhưng về mặt kỹ thuật, Git cho phép một Tag có thể ghim thẳng vào một khối dữ liệu **Blob** trôi nổi độc lập mà không cần thông qua bất kỳ commit hay file nào!
* Do đó, bước điều tra tiếp theo bắt buộc phải là: **Rà soát danh sách các Tag trong kho lưu trữ**.

---

## Deep Dive: Phân Tích Toàn Bộ Kiến Thức Kỹ Thuật

### 1. Cấu trúc 4 loại đối tượng cốt lõi của Git (Git Object Types)
Bên trong thư mục `.git/objects/`, Git quản lý mọi dữ liệu bằng 4 loại đối tượng cơ bản:
1. **Blob (Binary Large Object):** Chỉ lưu trữ nội dung thuần túy của dữ liệu (ruột file), không lưu tên file hay ngày tạo.
2. **Tree:** Đại diện cho thư mục, ánh xạ tên file/thư mục con với các mã hash của Blob tương ứng.
3. **Commit:** Lưu ảnh chụp trạng thái toàn cảnh của dự án tại một thời điểm, trỏ tới một Tree gốc và các commit cha.
4. **Tag:** Một đối tượng tham chiếu ghim vĩnh viễn vào một đối tượng cụ thể (có thể là Commit hoặc Blob).

### 2. Sự khác biệt bản chất giữa Branch và Tag
| Tiêu chí | Nhánh (Branch) | Thẻ (Tag) |
| :--- | :--- | :--- |
| **Bản chất con trỏ** | Con trỏ **di động** (Movable pointer). | Con trỏ **cố định** (Static bookmark). |
| **Hành vi khi commit mới** | Tự động tiến lên mốc commit mới nhất. | Đứng yên vĩnh viễn tại đối tượng đã ghim. |
| **Mục đích sử dụng** | Phát triển các luồng tính năng mới (`master`, `dev`). | Đánh dấu phiên bản phát hành (`v1.0.0`) hoặc dữ liệu đặc biệt. |

### 3. Bộ lệnh "Hạ tầng / Nội soi" Git (Plumbing Commands)
Trong khi các lệnh thông thường (`git log`, `git checkout`) là các lệnh giao diện mức cao (Porcelain), Git cung cấp lệnh cấp thấp `git cat-file` để trực tiếp kiểm tra ruột của cơ sở dữ liệu đối tượng:
* `git cat-file -t <tên_đối_tượng>`: Kiểm tra loại đối tượng (**type**). Cho biết đối tượng là `commit`, `tree`, `blob`, hay `tag`.
* `git cat-file -s <tên_đối_tượng>`: Kiểm tra kích thước tính bằng byte (**size**).
* `git cat-file -p <tên_đối_tượng>`: In nội dung thô bên trong ra màn hình (**pretty-print**).

---

## Step-by-Step Solution: Cách Thực Hiện Chi Tiết

### Bước 1: Clone kho lưu trữ về máy cá nhân
Mở Terminal trên Kali Linux:
```bash
cd ~/CTFLab/OverTheWire/Bandit/bandit30_31
git clone ssh://bandit30-git@bandit.labs.overthewire.org:2220/home/bandit30-git/repo
```
* **Mật khẩu của `bandit30`:** `jq9Dfg2rXsfYsWMgFuKlXhphjdH7USgX`

---

### Bước 2: Kiểm tra thư mục làm việc và loại trừ các giả thuyết
```bash
cd repo
cat README.md
git log --oneline
git branch -a
```
Xác nhận nhánh `master` chỉ có 1 commit duy nhất và không có nhánh phụ.

---

### Bước 3: Rà soát danh sách thẻ (Git Tags)
Thực thi lệnh kiểm tra các thẻ trong kho lưu trữ:
```bash
git tag
```
Kết quả hiển thị:
```text
secret
```
Phát hiện một thẻ bí mật mang tên **`secret`**!

---

### Bước 4: Khảo sát đối tượng được ghim bởi thẻ `secret`

#### Kiểm tra bản chất đối tượng:
```bash
git cat-file -t secret
```
Kết quả trả về:
```text
blob
```
👉 Thẻ `secret` này không trỏ vào một commit, mà nó **trỏ thẳng vào một khối dữ liệu Blob độc lập**!

#### Trích xuất mật khẩu từ khối Blob:
Có 2 cách tương đương để đọc nội dung của thẻ này:
* **Cách 1 (Dùng `git show`):**
  ```bash
  git show secret
  ```
* **Cách 2 (Dùng lệnh nội soi `git cat-file`):**
  ```bash
  git cat-file -p secret
  ```

Kết quả in ra mật khẩu của cấp độ tiếp theo:
```text
82NkymblpGBYmIXG6ZQ8YldBYstHpfUf
```

---

### Bước 5: Xác thực đăng nhập vào Bandit 31
Kết nối SSH đến cấp độ tiếp theo:
```bash
ssh bandit31@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu vừa tìm được:
```text
82NkymblpGBYmIXG6ZQ8YldBYstHpfUf
```
Đăng nhập thành công với dấu nhắc lệnh `bandit31@bandit:~$`.

---

## Common Pitfalls: Các Lỗi Thực Tế Đã Gặp Phải

| STT | Lỗi gặp phải | Nguyên nhân gốc rễ | Cách khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Mở `cat README.md` thấy file trêu ngươi rồi tưởng bế tắc | Chỉ tìm kiếm dữ liệu trong Working Tree hiện tại mà quên mất kho Git còn nhiều cấu trúc lưu trữ khác. | Kiểm tra toàn bộ 3 thành phần: Commits, Branches, và Tags. |
| **2** | Gõ `git show HEAD~1` bị báo lỗi ambiguous argument | Cố gắng lùi về quá khứ trong khi kho lưu trữ chỉ có duy nhất 1 commit (không có commit cha). | Chuyển hướng điều tra sang thẻ (tags) bằng lệnh `git tag`. |
| **3** | Không biết cách đọc nội dung của một Tag trỏ vào Blob | Nhầm tưởng `git checkout <tag>` là cách duy nhất để xem tag. Khi checkout một tag trỏ vào Blob sẽ bị lỗi. | Dùng `git show <tên_tag>` hoặc `git cat-file -p <tên_tag>`. |

---

## Bandit 30 → 31 Dạy Cho Chúng Ta Phải Hiểu Những Gì?

### 1. Bản đồ tư duy Trinh sát Git hoàn chỉnh (Full Reconnaissance Map)
Qua 3 màn chơi (28, 29, 30), Bandit đã hoàn thiện cho ta **Quy trình 3 bước trinh sát bắt buộc** khi điều tra bất kỳ kho lưu trữ Git nào:
1. **Bước 1 — Trục Thời Gian:** `git log --oneline -p` (Lịch sử commit trong quá khứ).
2. **Bước 2 — Trục Không Gian:** `git branch -a` (Các nhánh song song, nhánh máy chủ).
3. **Bước 3 — Trục Thẻ & Đối tượng rời:** `git tag` (Các thẻ đánh dấu, bản build, secret độc lập).

### 2. Kỹ thuật "Nội soi" Git chuyên sâu (Git Plumbing)
* Hiểu rằng tệp tin trong Git thực chất được bóc tách thành đối tượng **Blob**.
* Biết cách sử dụng `git cat-file -t` và `git cat-file -p` để thẩm vấn trực tiếp bất kỳ mã băm SHA-1 nào trong cơ sở dữ liệu đối tượng của Git.

### 3. Bài học thực tế sống còn về Bảo mật & DevSecOps (Secret Leakage via Tags)
* **Sai lầm phổ biến của lập trình viên:**
  * Lập trình viên xóa code chứa API Key hoặc Database Password trên nhánh chính (`master`) và nghĩ rằng hệ thống đã an toàn.
  * Tuy nhiên, trong quá khứ họ đã từng tạo một Tag (ví dụ: `v0.9-beta`, `release-old`) ghim vào đúng commit hoặc blob chứa secret đó.
* **Hậu quả bảo mật:**
  * Khi clone repository, Git tự động tải về **toàn bộ các Tag**.
  * Kẻ tấn công hoặc bot tự động luôn chạy `git tag` để rà soát các phiên bản cũ và các thẻ đặc biệt.
  * **Quy tắc vàng trong DevSecOps:** Khi thực hiện kiểm toán bảo mật (Security Audit), bắt buộc phải quét secret trên **All Commits + All Branches + All Tags**!

---

## Final Result
- **Next User:** `bandit31`
- **Next Password:** `82NkymblpGBYmIXG6ZQ8YldBYstHpfUf`
