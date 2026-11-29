# 🏴‍☠️ CTFLAB // CTFTIME COMMAND CENTER & TACTICAL SOP

```yaml
Operator: "r00tK1ngX"
Role: "Solo Netrunner / Syndicate Commander"
Base_Directory: "/home/r00tK1ngX/CTFLab/CTFtime"
Classification: "Tactical Operations, Exploit Vault & Knowledge Base"
Architecture: "Encapsulated Challenge Isolation (flag.txt + writeup.md per challenge)"
System_Status: "OPERATIONAL"
```

---

## ⚡ 1. QUICK LAUNCHER (KHỞI TẠO CHIẾN DỊCH & CHALLENGE)

### 🔹 Bước 1: Khởi tạo giải đấu mới
```bash
./ctf-init.sh <TEN_GIAI_DAU> [PLATFORM_URL]
# Ví dụ:
./ctf-init.sh CSS_CTF_2026 https://ctf.cybersecurity.sydney/
```

### 🔹 Bước 2: Tạo challenge / dạng bài chuẩn chỉnh
Di chuyển vào thư mục sự kiện và dùng `chall-init.sh`:
```bash
cd events/<TEN_GIAI_DAU>
./chall-init.sh <CATEGORY> <TEN_CHALLENGE>
# Ví dụ:
./chall-init.sh web baby_sqli
./chall-init.sh crypto rsa_revenge
./chall-init.sh pwn ret2libc_easy
```

---

## 🏗️ 2. KIẾN TRÚC ĐÓNG GÓI CHUẨN HÓA (ENCAPSULATED STRUCTURE)

Mọi dạng bài trong từng chủ đề đều được cô lập thành một không gian độc lập, tự chứa đầy đủ chiến lợi phẩm và tư duy:

```
events/<TEN_GIAI_DAU>/
├── chall-init.sh -> ...        # Công cụ tạo dạng bài nhanh
├── writeup-gen.sh -> ...       # Công cụ sinh writeup chuyên sâu
├── sync-flags.sh -> ...        # Quét và tổng hợp toàn bộ cờ đã loot
├── MISSION_BRIEF.md            # Dashboard giải đấu, URL, ranking & mission briefing
├── web/
│   └── <TEN_DẠNG_BÀI>/
│       ├── src/                # Source code đính kèm của ban tổ chức
│       ├── solve.py            # Script khai thác (requests/session)
│       ├── flag.txt            # 🚩 CỜ THU HOẠCH ĐƯỢC CỦA RIÊNG BÀI NÀY
│       ├── writeup.md          # 📝 WRITEUP PHÂN TÍCH TƯ DUY NGƯỜI RA ĐỀ
│       └── notes.md            # Ghi chép trinh sát ban đầu
├── pwn/
│   └── <TEN_DẠNG_BÀI>/
│       ├── src/                # Binary ELF, libc.so, ld-linux.so
│       ├── exploit.py          # Script khai thác pwntools
│       ├── flag.txt            # 🚩 Flag riêng của bài
│       └── writeup.md          # 📝 Writeup 7 tầng
├── crypto/
│   └── <TEN_DẠNG_BÀI>/
│       ├── solve.py            # Script cryptanalysis (PyCryptodome/Sage)
│       ├── flag.txt
│       └── writeup.md
├── reverse/
├── forensics/
├── misc/
├── ai_ml/
└── osint/
```

---

## 🚩 3. CÔNG CỤ TẠO WRITEUP CHUYÊN SÂU (`writeup-gen.sh`)

Mục tiêu tối thượng của CTF không chỉ là cướp cờ mà là **tích lũy tri thức trường tồn và giải mã tư duy người ra đề**.

Tại thư mục giải đấu:
```bash
./writeup-gen.sh <CATEGORY> <TÊN_CHALLENGE>
# Hoặc chạy trực tiếp bên trong thư mục bài thi:
cd web/baby_sqli && ../../writeup-gen.sh
```

Writeup được sinh ra trực tiếp tại `<category>/<tên_challenge>/writeup.md` với cấu trúc 7 tầng chuyên sâu:
1. **Executive Summary**: Tóm tắt 2 câu về bản chất lỗ hổng.
2. **Recon & Root Cause Analysis**: Phân tích đoạn mã nguồn bị lỗi và tại sao nó phát sinh.
3. **Challenge Author Mindset & Intent**: 
   - Tác giả muốn dạy/thử thách kỹ thuật gì?
   - Tác giả đã gài bẫy tâm lý (Rabbit holes) ở đâu?
   - Bài toán này giải theo cách dự kiến (Intended) hay lỗi bất ngờ (Unintended)?
4. **Step-by-step Exploitation & Full PoC Script**: Code chạy 1 lần lấy cờ từ A -> Z.
5. **Captured Flag**: Trích xuất trực tiếp từ `flag.txt` của bài thi.
6. **Key Takeaways & Lessons Learned**: Đúc kết kinh nghiệm cho các giải sau.
7. **Remediation & Defense-in-Depth**: Góc nhìn phòng thủ, cách vá triệt để mã nguồn.

---

## 📡 4. TỔNG HỢP CỜ TỰ ĐỘNG (`sync-flags.sh`)

Để kiểm tra nhanh toàn bộ cờ đã loot trong giải đấu:
```bash
cd events/<TEN_GIAI_DAU>
./sync-flags.sh
```
Lệnh sẽ tự động quét tất cả các file `flag.txt` từ các thư mục con và hiển thị bảng trạng thái trực quan.
