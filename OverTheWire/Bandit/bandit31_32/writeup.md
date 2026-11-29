# Writeup: Bandit Level 31 → Level 32

## Objective
Lấy mật khẩu của cấp độ tiếp theo (`bandit32`).
Ở cấp độ này, thử thách tạo ra một bước ngoặt lớn về tư duy: thay vì tiếp tục tìm kiếm mật khẩu ẩn trong kho lưu trữ (chế độ chỉ đọc - Read-only), người chơi phải đóng vai trò là một lập trình viên thực hiện tương tác hai chiều (**Write & Push**). Mục tiêu là tạo tệp tin `key.txt` với nội dung chính xác, vượt qua cơ chế chặn tệp của `.gitignore`, đóng gói commit và đẩy mã nguồn lên máy chủ (`git push`) để kích hoạt kịch bản kiểm tra tự động (**Git Server Hook**) nhằm trích xuất mật khẩu của `bandit32`.

---

## Ý Tưởng Cốt Lõi & Tư Duy Phá Án (The Detective Mindset)

### 1. Sự chuyển dịch tư duy: Từ "Tìm kiếm" sang "Tương tác / Làm theo yêu cầu"
* **Ở các màn trước (28, 29, 30):** Mật khẩu luôn được giấu sẵn trong kho Git (ở commit cũ, nhánh phụ `dev`, hoặc thẻ `tag`).
* **Ở màn 31:** Khi mở tệp `README.md`, tác giả đưa ra một bản đặc tả yêu cầu:
  ```text
  This time your task is to push a file to the remote repository.

  Details:
      File name: key.txt
      Content: 'May I come in?'
      Branch: master
  ```
  👉 **Mật khẩu không hề có sẵn trong repo!** Mật khẩu đóng vai trò như một phần thưởng chỉ xuất hiện khi ta đáp ứng đúng "thủ tục gõ cửa" của người gác cổng máy chủ.

---

## Phân Tích Chuyên Sâu Các Cạm Bẫy & Lỗi Thực Tế Đã Trải Qua

### 🔴 CẠM BẪY ĐẶC BIỆT: Lỗi `rejected master -> master (fetch first)`

Đây là lỗi kinh điển nhất mà người chơi đã gặp phải trên terminal khi thực hiện lệnh push:

#### 1. Hiện trường vụ lỗi trên Terminal:
```text
┌──(r00tK1ngX㉿MSI)-[~/CTFLab/OverTheWire/Bandit/bandit31_32/repo]
└─$ git push origin master
backend: gibson-0
bandit31-git@bandit.labs.overthewire.org's password:
To ssh://bandit.labs.overthewire.org:2220/home/bandit31-git/repo
 ! [rejected]        master -> master (fetch first)
error: failed to push some refs to 'ssh://bandit.labs.overthewire.org:2220/home/bandit31-git/repo'
hint: Updates were rejected because the remote contains work that you do not have locally.
hint: This is usually caused by another repository pushing to the same ref.
hint: If you want to integrate the remote changes, use 'git pull' before pushing again.
```

#### 2. Bản chất kỹ thuật ngầm trong Git:
Hãy nhìn vào sơ đồ thời gian mốc commit:

```text
LÚC BẠN CLONE VỀ:
Máy chủ từ xa:  [d8580d6] ──(clone)──> Máy Kali của bạn: [d8580d6]

TRONG LÚC BẠN LOAY HOAY CẤU HÌNH TRÊN MÁY:
Máy chủ OverTheWire bị reset/thay đổi sang mốc mới: [03653d5] !

LÚC BẠN GÕ LỆNH GIT PUSH:
Máy chủ:        Đang ở mốc mới [03653d5]
Máy của bạn:    Đang dựa trên mốc cũ [d8580d6] ──> [31ff3a9] (Commit chứa key.txt)
```

* **Xung đột xảy ra:** Commit `31ff3a9` trên máy bạn được sinh ra từ commit cha cũ `d8580d6`.
* Trong khi đó, nhánh `master` trên máy chủ đã chuyển sang mốc `03653d5`.
* **Cơ chế bảo vệ của Git:** Git phát hiện ra hai mốc commit này không nằm trên cùng một đường thẳng kế thừa trực tiếp (**Non-Fast-Forward**). Nếu Git cho phép bạn đẩy đè lên, máy chủ sẽ bị mất dữ liệu mốc `03653d5`. Vì vậy Git từ chối và ra lệnh: **`fetch first`** *(Phải kéo bản mới nhất của máy chủ về xem trước đã!)*.

#### 3. Ví dụ liên hệ thực tế trong doanh nghiệp:
Tình huống này xảy ra hàng ngày tại mọi công ty công nghệ:
* **8h00 sáng:** Bạn và đồng nghiệp (tên là Nam) cùng mở máy tính và lấy code mới nhất từ GitHub về. Lúc này máy bạn và máy anh Nam đều ở chung mốc `Commit A`.
* **10h00:** Anh Nam code xong tính năng của anh ấy trước, anh ấy gõ `git push` lên GitHub. Nhánh `master` trên GitHub lập tức nhảy lên mốc `Commit B` (của Nam).
* **10h05:** Bạn cũng code xong tính năng của mình. Bạn gõ `git push` lên GitHub.
* **GitHub lập tức chặn bạn lại và báo:**
  ```text
  ! [rejected] master -> master (fetch first)
  ```
* 👉 **Lời cảnh báo của Git:** *"Khoan đã! Anh Nam đã đẩy code mới lên GitHub trước bạn rồi. Code trên máy bạn đang bị lỗi thời. Bạn không được phép đẩy đè lên làm mất code của anh Nam! Bạn phải dùng `git pull` để kéo code của Nam về máy, ghép hai phần code lại chạy thử ổn thỏa, rồi mới được push lên!"*.

#### 4. Giải pháp khắc phục:
* **Trong môi trường công ty:** Dùng `git pull` hoặc `git pull --rebase` để kéo code mới về và giải quyết xung đột (conflict).
* **Trong môi trường CTF Bandit (Khi máy chủ bị reset):** 
  Ta không cần giữ lại commit cũ của mình mà cần đồng bộ 100% về mốc mới nhất của server bằng 2 lệnh:
  ```bash
  git fetch origin
  git reset --hard origin/master
  ```
  Sau đó tạo lại file `key.txt` trên nền commit mới và push lại bình thường.

---

### 🔴 Các Lỗi Khác Đã Gặp Phải & Cách Khắc Phục

| STT | Lỗi thực tế | Cơ chế bên dưới | Giải pháp |
| :---: | :--- | :--- | :--- |
| **1** | File `key.txt` bị thừa dấu nháy `'May I come in?'` | Nhầm lẫn dấu nháy đơn `'` trong văn bản đặc tả README là ký tự ruột của file. | Dùng `echo "May I come in?" > key.txt` để ruột file chỉ có chữ thuần túy. |
| **2** | `git add .` vô tác dụng ➡️ `nothing to commit` | Tệp ẩn `.gitignore` chứa dòng `*.txt`, tự động bỏ qua mọi file đuôi `.txt`. | Dùng cờ ép buộc: `git add -f key.txt`. Kiểm tra bằng `git status --ignored`. |
| **3** | Bị lỗi `Author identity unknown` khi commit | Git bắt buộc phải ghi danh tính người tạo vào metadata của commit. | Khai báo cấu hình: `git config --global user.name` và `user.email`. |
| **4** | Tưởng rằng thất bại khi thấy `[remote rejected] (pre-receive hook declined)` | Dòng chữ đỏ ở cuối là do server cố tình `exit 1` để từ chối lưu file, nhằm giữ repo luôn sạch cho người chơi sau. | Đọc kỹ luồng phản hồi phía trên (`remote: Well done!`) để lấy mật khẩu. |

---

## Deep Dive: Cơ Chế Git Server Hooks & Nền Tảng CI/CD

### 1. Chuyện gì thực sự diễn ra khi bạn gõ `git push`?
Khi client gửi dữ liệu lên máy chủ từ xa thông qua SSH, quy trình xử lý trải qua một bộ lọc kiểm duyệt tự động:

```text
[Máy khách Kali Linux]                                  [Máy chủ OverTheWire]
   git push origin master  ──(Gửi gói commit qua SSH)──>   Nhận dữ liệu vào bộ đệm
                                                                    │
                                                                    ▼
                                                       KÍCH HOẠT: pre-receive hook
                                                       (Script Bash kiểm tra tự động)
                                                                    │
        ┌───────────────────────────────────────────────────────────┴────────────────────────────────────────┐
        ▼                                                                                                    ▼
[Nội dung key.txt SAI]                                                               [Nội dung key.txt ĐÚNG]
- In thông báo từ chối                                                               - In thông báo: "Well done!"
- Trả về mã lỗi: exit 1                                                              - IN MẬT KHẨU BANDIT 32!
                                                                                     - Trả về mã lỗi: exit 1 (để giữ sạch repo)
        │                                                                                                    │
        └───────────────────────────────────────────────────────────┬────────────────────────────────────────┘
                                                                    ▼
                                                    Gửi toàn bộ dòng in (remote: ...)
                                                    và mã từ chối về terminal máy khách!
```

---

## Step-by-Step Solution: Các Bước Thực Hiện Chuẩn Xác

### Bước 1: Khởi tạo danh tính Git
```bash
git config --global user.name "r00tK1ngX"
git config --global user.email "dungkingdng2003@gmail.com"
```

### Bước 2: Đồng bộ về mốc commit mới nhất của máy chủ
```bash
cd ~/CTFLab/OverTheWire/Bandit/bandit31_32/repo
git fetch origin
git reset --hard origin/master
```

### Bước 3: Tạo tệp `key.txt` chuẩn xác (không dấu nháy)
```bash
echo "May I come in?" > key.txt
cat key.txt
```

### Bước 4: Vượt rào `.gitignore` bằng cờ ép buộc `-f` và tạo commit
```bash
git add -f key.txt
git commit -m "push file key.txt"
```

### Bước 5: Đẩy lên máy chủ và nhận mật khẩu
```bash
git push origin master
```
Nhập mật khẩu của `bandit31`: `82NkymblpGBYmIXG6ZQ8YldBYstHpfUf`.

Màn hình terminal hiển thị phản hồi từ server hook:
```text
Enumerating objects: 4, done.
Counting objects: 100% (4/4), done.
Writing objects: 100% (3/3), 335 bytes | 335.00 KiB/s, done.
Total 3 (delta 0), reused 0 (delta 0)
remote: ### Attempting to validate files... ####
remote:
remote: .oOo.oOo.oOo.oOo.oOo.oOo.oOo.oOo.oOo.oOo.
remote:
remote: Well done! Here is the password for the next level:
remote: pWuj5jBQ6IgV0NXwiH6g1pXRF8S1YvbT
remote:
remote: .oOo.oOo.oOo.oOo.oOo.oOo.oOo.oOo.oOo.oOo.
remote:
To ssh://bandit.labs.overthewire.org:2220/home/bandit31-git/repo
 ! [remote rejected] master -> master (pre-receive hook declined)
error: failed to push some refs to 'ssh://bandit.labs.overthewire.org:2220/home/bandit31-git/repo'
```

---

## Bandit 31 → 32 Giúp Chúng Ta Hiểu Được Những Gì?

1. **Hiểu bản chất của `.gitignore` và cách vượt rào:** Biết cách kiểm tra file bị chặn (`git status --ignored`) và biết khi nào cần dùng `git add -f`.
2. **Hiểu bản chất của xung đột đẩy mã nguồn (`fetch first`):** Nắm vững lý do Git bảo vệ lịch sử commit máy chủ khi có sự phân nhánh, và biết cách dùng `git fetch` cùng `git reset --hard` để tái đồng bộ.
3. **Nền tảng của CI/CD và Git Server Hooks:** Hiểu rằng máy chủ Git không chỉ lưu trữ mà còn có thể kích hoạt các kịch bản kiểm tra bảo mật, chạy test tự động khi nhận code từ lập trình viên.
4. **Tư duy đọc phản hồi an toàn thông tin:** Không bao giờ bỏ cuộc chỉ vì dòng chữ báo lỗi ở cuối; luôn đọc toàn bộ thông điệp phản hồi từ máy chủ.

---

## Final Result
- **Next User:** `bandit32`
- **Next Password:** `pWuj5jBQ6IgV0NXwiH6g1pXRF8S1YvbT`
