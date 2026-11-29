# 📖 CẨM NANG TÁC CHIẾN CTFTIME (STANDARD OPERATING PROCEDURE)

```yaml
Operator: "r00tK1ngX"
Workspace: "/home/r00tK1ngX/CTFLab/CTFtime"
Engine_Status: "OPERATIONAL"
Architecture: "Encapsulated Challenge Isolation (flag.txt + writeup.md per challenge)"
Updated_At: "2026-09-28"
```

---

## ⚡ 1. BẢNG TRA CỨU LỆNH NHANH (QUICK CHEATSHEET)

| Tác vụ | Lệnh Terminal | Thư mục thực thi |
| :--- | :--- | :--- |
| **Khởi tạo giải mới** | `./ctf-init.sh <TÊN_GIẢI> [URL]` | `~/CTFLab/CTFtime/` |
| **Khởi tạo dạng bài mới** | `./chall-init.sh <CATEGORY> <TÊN_BÀI>` | `~/CTFLab/CTFtime/events/<TÊN_GIẢI>/` |
| **Tạo Writeup chuyên sâu** | `./writeup-gen.sh <CATEGORY> <TÊN_BÀI>` | `~/CTFLab/CTFtime/events/<TÊN_GIẢI>/` |
| **Xem bảng cờ đã loot** | `./sync-flags.sh` | `~/CTFLab/CTFtime/events/<TÊN_GIẢI>/` |
| **Xem tiến độ giải đấu** | `cat MISSION_BRIEF.md` | `~/CTFLab/CTFtime/events/<TÊN_GIẢI>/` |

---

## 🧭 2. QUY TRÌNH 4 BƯỚC THỰC CHIẾN TỪ A ĐẾN Z

### 🔹 BƯỚC 1: KHỞI TẠO CHIẾN DỊCH
Khi thấy giải đấu mở trên `ctftime.org`:
```bash
cd ~/CTFLab/CTFtime
./ctf-init.sh CSS_CTF_2026 https://ctf.cybersecurity.sydney/
cd events/CSS_CTF_2026
```
- Mở file `MISSION_BRIEF.md` kiểm tra thông số mục tiêu.

---

### 🔹 BƯỚC 2: KHỞI TẠO DẠNG BÀI & NẠP ĐỀ (ENCAPSULATION)
Khi chọn được bài thi (ví dụ: bài Web `baby_auth` hoặc bài Pwn `ret2win`):
```bash
./chall-init.sh web baby_auth
```
Lệnh sẽ tự động sinh:
- `web/baby_auth/src/` -> Bỏ source code / attachments của BTC vào đây.
- `web/baby_auth/solve.py` -> Script khai thác đã có sẵn khung requests.
- `web/baby_auth/flag.txt` -> Nơi lưu flag của riêng bài này.
- `web/baby_auth/writeup.md` -> Template mổ xẻ tư duy tác giả 7 tầng.
- `web/baby_auth/notes.md` -> Nháp recon.

---

### 🔹 BƯỚC 3: TẤN CÔNG & LƯU CỜ (EXPLOIT & LOOT)
- Viết logic exploit vào `solve.py` (hoặc `exploit.py` đối với Pwn).
- Khi script xuất cờ, lưu ngay vào `flag.txt`:
```bash
echo "CSS{flag_vua_loot_duoc}" > web/baby_auth/flag.txt
```
- Nộp flag lên hệ thống của BTC để tích lũy điểm số cho Team `DTU_CTF`.
- Chạy `./sync-flags.sh` bất cứ lúc nào để kiểm tra danh sách toàn bộ flag đã chiếm đoạt.

---

### 🔹 BƯỚC 4: ĐÚC KẾT WRITEUP & KHẮC CỐT TƯ DUY (QUAN TRỌNG NHẤT)
Ngay sau khi có cờ:
- Mở `web/baby_auth/writeup.md` để hoàn thiện 7 phần:
  1. Executive Summary
  2. Recon & Root Cause
  3. Author Mindset & Intended vs Unintended
  4. Step-by-step Exploit
  5. Flag
  6. Key Takeaways
  7. Remediation
