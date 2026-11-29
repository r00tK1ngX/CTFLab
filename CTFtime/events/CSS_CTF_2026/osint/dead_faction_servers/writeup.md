---
title: "Dead Faction Servers"
ctf_event: "CSS_CTF_2026"
category: "osint"
difficulty: "Easy"
points: 10
date: "2026-10-01"
operator: "r00tK1ngX"
flag: "CSSCTF{u_g0t_130d_508}"
tags: [osint, github, git-forensics, base64, commit-history, branch-recon]
---

# 🚩 [WRITEUP] DEAD FACTION SERVERS (OSINT / GIT RECON)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt cốt lõi**: Thử thách **Dead Faction Servers** mô phỏng một bài toán điều tra vết tích phát triển phần mềm (GitHub Account & Repository OSINT). Bắt đầu từ handle mục tiêu `bobdev508`, người chơi phải vượt qua hàng loạt mồi nhử (Decoys / Honeypots) để tìm ra 2 mảnh khóa truy cập bị chia đôi: một nửa được mã hóa Base64 ẩn trong lịch sử commit bị xóa của file `.env.local`, nửa còn lại được giấu trên branch phụ `experimental/auth-rework` trong file ghi chú kỹ thuật `auth_notes.md`.
- **Mục tiêu**: Thu thập và ghép nối 2 mảnh khóa rải rác trên hạ tầng GitHub của `bobdev508`.
- **Lỗ hổng / Kỹ thuật chính**: Rò rỉ bí mật trong lịch sử Git (Git commit history secret leakage) và thiếu kiểm soát các nhánh phát triển thử nghiệm (Dangling development branches).

---

## 02. TRINH SÁT & MỔ XẺ DỮ LIỆU (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (GitHub User Enumeration)
Dò tìm handle `bobdev508` trên GitHub API:
```bash
curl -s https://api.github.com/users/bobdev508
curl -s https://api.github.com/users/bobdev508/repos
```

Kết quả phát hiện 2 repository công khai:
1. `bobdev508/decoy-project`
2. `bobdev508/dashboard-app`

### B. Vạch Trần Hệ Thống Mồi Nhử (Decoy Triage)
Qua kiểm tra mã nguồn, tác giả đã cố tình đặt 3 cờ giả nhằm đánh lừa các công cụ tự động regex:
```diff
@@ DANH SÁCH MỒI NHỬ / FAKE FLAGS PHÁT HIỆN @@
- Decoy 1: decoy-project/old_config.txt -> CTF{th1s_1s_n0t_th3_r34l_fl4g}
- Decoy 2: dashboard-app/app.py -> CTF{n0t_qu1t3_1t}
- Decoy 3: dashboard-app/utils.py -> CTF{4ls0_n0t_r34l}
! Nhận định: Tất cả các cờ giả đều dùng định dạng CTF{...}, trong khi format thật của giải là CSSCTF{...}.
```

### C. Mổ Xẻ Điểm Gãy Bảo Mật: Khôi Phục 2 Mảnh Khóa Thật
1. **Mảnh 1 (Commit Diff Analysis)**:
   - Trong `dashboard-app`, commit `99291d3` có message: *"Remove committed secrets, oops"*.
   - So sánh diff với commit trước đó `be82c69`, phát hiện file `.env.local` bị xóa chứa:
     ```bash
     SECRET_PART=Q1NTQ1RGe3VfZzA=
     ```
   - Giải mã Base64:
     ```text
     Q1NTQ1RGe3VfZzA=  -->  CSSCTF{u_g0
     ```

2. **Mảnh 2 (Branch Enumeration)**:
   - Kiểm tra các branch từ xa (`git branch -a`), phát hiện nhánh `remotes/origin/experimental/auth-rework`.
   - Xem nội dung commit `b72b7ff` trên nhánh này, phát hiện file `auth_notes.md`:
     ```text
     # Auth rework notes (WIP, don't merge yet)
     Reminder to self — temp bypass code for local testing only:
     bypass_suffix = "t_130d_508}"
     ```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
- 🎯 **Ý đồ cốt lõi**:
  - Mô phỏng hành vi thực tế của các kỹ sư lập trình bất cẩn: vô tình commit secret lên Git rồi dùng `git rm` ở commit tiếp theo thay vì rewrite history / BFG Repo-Cleaner / git filter-repo.
  - Kiểm tra kỹ năng kiểm toán toàn diện mã nguồn Git: không chỉ đọc file ở commit `HEAD` của `main` mà phải quét toàn bộ các nhánh ẩn (`experimental/*`) và các commit cũ trong reflog.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Tên repo `decoy-project` là bẫy rõ ràng nhất, nhưng ngay cả trong repo "thật" `dashboard-app`, các biến `DEBUG_TOKEN` trong code cũng là bẫy phân tán sự chú ý.
  - Mảnh 1 bị mã hóa Base64 để tránh các công cụ grep chuỗi đơn giản.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Clone toàn bộ các repo và toàn bộ branch của user `bobdev508`:
   ```bash
   git clone https://github.com/bobdev508/dashboard-app
   ```
2. **Bước 2**: Duyệt lịch sử commit để tìm các tệp môi trường bị xóa:
   ```bash
   git log -p -- .env.local
   # Trích xuất: SECRET_PART=Q1NTQ1RGe3VfZzA= -> CSSCTF{u_g0
   ```
3. **Bước 3**: Checkout sang nhánh phát triển thử nghiệm `experimental/auth-rework`:
   ```bash
   git checkout experimental/auth-rework
   cat auth_notes.md
   # Trích xuất: bypass_suffix = "t_130d_508}"
   ```
4. **Bước 4**: Ghép 2 mảnh:
   ```text
   Piece 1: CSSCTF{u_g0
   Piece 2: t_130d_508}
   Combined: CSSCTF{u_g0t_130d_508}
   ```
5. **Bước 5**: Submit cờ lên CTFd platform (+10 points).

### 💻 PoC / Exploit Script Hoàn Chỉnh
Chi tiết tại [`solve.py`](file:///home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/dead_faction_servers/solve.py).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```ini
[░▒▓█ ⚡ VERIFIED CTFD FLAG CAPTURE █▓▒░]
Recovered Flag: CSSCTF{u_g0t_130d_508}
Status: CORRECT (+10 Points)
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Git Never Forgets**: Một commit bị xóa bằng `git rm` vẫn tồn tại mãi mãi trong cây commit graph của Git trừ khi được triệt phá hoàn toàn bằng rewrite history.
- 🌿 **Branch Auditing**: Luôn kiểm tra toàn bộ các nhánh rẽ (`git branch -a`), vì lập trình viên thường để lại code thử nghiệm, hardcoded token hoặc debug note trên các branch cá nhân.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Git Secret Scanning & Pre-commit Hooks**: Cài đặt các công cụ như `gitleaks` hoặc `trufflehog` trong CI/CD pipeline và pre-commit hook để ngăn chặn secret bị commit ngay từ đầu.
- 🔒 **Thu hồi và Rotate Khóa ngay lập tức**: Khi secret vô tình bị push lên remote, phải coi như secret đó đã bị lộ (Compromised) và thực hiện revoke/rotate ngay lập tức, không chỉ đơn thuần là xóa file trong commit mới.
