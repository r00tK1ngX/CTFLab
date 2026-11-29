---
title: "the_false_timeline"
ctf_event: "CSS_CTF_2026"
category: "forensics"
difficulty: "Medium"
points: 199
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{kai_did_not_do_it}"
tags: [forensics, ext4, timeline_analysis, log_correlation, auditd, timestomp, aes_gcm]
---

# 🚩 [WRITEUP] The False Timeline (FORENSICS - 199 PTS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt cốt lõi**: Bài thi mô phỏng một cuộc điều tra sự cố số (Digital Forensics & Incident Response - DFIR) trên phân vùng `ext4` (128 MB) của máy chủ chuyển tiếp không gian `nexus_relay`. Kẻ tấn công nội gián đã thực hiện thao tác trích xuất dữ liệu khẩn cấp trái phép, sau đó ngụy tạo log ứng dụng `var/log/nexus/relay.log` để đổ tội cho kỹ sư `KAI-7`. Bằng kỹ thuật đối soát chéo đa nguồn nhật ký (**Multi-Source Log Correlation**) giữa `relay.log`, `auth.log`, `audit.log`, cơ sở dữ liệu `metadata.db` và phát hiện dấu vết làm sai lệch mtime (**Timestomping**) trên cache tệp khóa bí mật `.ekey-cache`, ta giải mã ra dòng thời gian thực tế của vụ xâm nhập, thu hồi khóa AES-GCM 256-bit và giải mã bức điện cứu hộ chứa cờ.
- **Mục tiêu tác chiến**: Khôi phục dòng thời gian thực của sự cố, chứng minh sự vô tội của KAI-7 và giải mã khóa khẩn cấp `.ekey-cache`.
- **Lỗ hổng cốt lõi**: Nhật ký ứng dụng cấp cao (`relay.log`) chạy trong user-space không được ký số bảo vệ toàn vẹn nên dễ bị ngụy tạo, nhưng kẻ tấn công không thể xóa sạch dấu vết sự kiện ở tầng nhân hệ thống (`auditd`) và phiên xác thực PAM (`auth.log`).
- **Chiến lợi phẩm**: `CSSCTF{kai_did_not_do_it}`

---

## 02. TRINH SÁT & ĐỐI SOÁT VẬT CHỨNG (RECON & FORENSIC CORRELATION)

### A. Triage Ban Đầu & Bóc Tách File Image
- Tệp đề bài cung cấp: `nexus_relay.img.xz` giải nén ra `nexus_relay.img` định dạng Linux ext4 raw filesystem.
- Mount phân vùng và duyệt cấu trúc thư mục nhật ký:
  - `var/log/nexus/relay.log`: Ghi nhận sự kiện `2101-10-01T03:17:03+10:00 relay-core[1847]: WARN export request accepted principal=KAI-7 resource=emergency-core`.
  - Nếu chỉ nhìn vào nhật ký này, mọi cáo buộc sẽ đổ dồn lên KAI-7.

### B. Mâu Thuẫn Dòng Thời Gian (The Timeline Conflict)
- Kiểm tra `var/log/auth.log`:
  ```text
  Oct 1 03:05:41 nx-17 sshd[1822]: pam_unix(sshd:session): session closed for user kai
  ```
  `KAI-7` đã ngắt kết nối SSH từ lúc `03:05:41`, hoàn toàn không thể thực hiện lệnh `export` lúc `03:17:03`!
- Kiểm tra nhật ký kiểm toán tầng nhân `var/log/audit/audit.log` & SQLite `var/lib/nexus/metadata.db`:
  - Tìm thấy phiên làm việc ẩn danh `aab0c8b2-f8b1-4f11-9a72-6d8123a1005a` thuộc tài khoản dịch vụ `svc-relay`.
  - Phiên này gọi lệnh `nx-export --emergency` vào đúng thời điểm Unix epoch: `4157543568`.
  - Kẻ tấn công đã thực thi lệnh `touch -r /etc/machine-id /var/cache/nexus/.ekey-cache` nhằm làm giả timestamp sửa đổi của tệp khóa tàng hình.

---

## 03. TƯ DUY TÁC GIẢ & Ý ĐỒ THIẾT KẾ LAB (AUTHOR MINDSET)

- 🎯 **Tác giả muốn người chơi học được gì? (Author's Pedagogical Goal)**:
  1. **Tư duy DFIR chuyên nghiệp**: Không bao giờ được tin tưởng một nguồn log duy nhất (Single Source of Truth Fallacy), đặc biệt là Application Logs ở tầng người dùng rất dễ bị chỉnh sửa hoặc inject chuỗi giả mạo.
  2. **Kỹ năng đối soát chéo (Cross-Correlation)**: Phải kết hợp giữa Auth Logs (PAM/SSHD), Auditd Kernel Events, SQLite State Database và File Metadata Inode Timestamps để tái dựng bức tranh toàn cảnh không thể chối cãi.
  3. **Kỹ thuật phát hiện Timestomping**: Kẻ tấn công thường dùng `touch -r` để đồng bộ timestamp của file độc hại với các file hệ thống như `/etc/machine-id`. Bằng chứng auditd ghi lại syscall `utimensat` chính là con dao vạch trần hành vi này.

- 🕳️ **Bẫy tâm lý (The Rabbit Hole)**:
  - Tác giả cố tình để log `relay.log` rất to rõ, nêu đích danh `principal=KAI-7`. Người chơi thiếu kinh nghiệm sẽ vội vàng kết luận hoặc dùng tên KAI-7 làm khóa giải mã và đi vào ngõ cụt.

---

## 04. QUY TRÌNH GIẢI MÃ KHÓA & BUNG DỮ LIỆU (STEP-BY-STEP EXPLOITATION)

### Thuật Toán Sinh Khóa Trong `opt/nexus/lib/exporter.py`
Mã nguồn hàm trích xuất tiết lộ công thức dẫn xuất khóa AES-GCM:
$$\text{Key} = \text{SHA256}(\text{machine\_id} \parallel \text{"|"} \parallel \text{session\_uuid} \parallel \text{"|"} \parallel \text{event\_epoch})$$
- `machine_id`: `8f3b2a1c9e4d56781234abcd567890ef` (đọc từ `/etc/machine-id`)
- `session_uuid`: `aab0c8b2-f8b1-4f11-9a72-6d8123a1005a` (khôi phục từ `metadata.db`)
- `event_epoch`: `4157543568` (thời điểm thực tế từ `audit.log`)

### Cấu Trúc Khối Dữ Liệu `.ekey-cache`:
- 8 bytes đầu: Magic Header `b"NXKEY_V1"`
- 12 bytes tiếp theo: IV/Nonce của AES-GCM
- Phần còn lại: Ciphertext + 16-byte Auth Tag

### 💻 PoC / Exploit Script Hoàn Chỉnh (`solve.py`)
```python
import os
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def derive_emergency_key(machine_id: str, session_uuid: str, event_epoch: int) -> bytes:
    material = f"{machine_id.strip()}|{session_uuid.strip()}|{int(event_epoch)}"
    return hashlib.sha256(material.encode('utf-8')).digest()

def solve():
    machine_id = "8f3b2a1c9e4d56781234abcd567890ef"
    session_uuid = "aab0c8b2-f8b1-4f11-9a72-6d8123a1005a"
    event_epoch = 4157543568

    with open("/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/forensics/the_false_timeline/src/extracted/var/cache/nexus/.ekey-cache", "rb") as f:
        data = f.read()

    header = data[:8]  # b'NXKEY_V1'
    nonce = data[8:20]
    ciphertext = data[20:]

    key = derive_emergency_key(machine_id, session_uuid, event_epoch)
    aesgcm = AESGCM(key)
    flag = aesgcm.decrypt(nonce, ciphertext, None).decode('utf-8')
    print(f"[+] Flag captured: {flag}")
    return flag

if __name__ == "__main__":
    solve()
```

---

## 05. CHIẾN LỢI PHẨM (FLAG CAPTURE)
```text
CSSCTF{kai_did_not_do_it}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật thu nạp**: Nắm vững phương pháp phân tích Inode Timestamps (MACB: Modified, Accessed, Changed, Birth) và cơ chế Auditd syscall tracking.
- 🛠️ **Công cụ thành thạo**: `sleuthkit` (`fls`, `istat`), `audit2allow` / log correlation parsers, Python `cryptography.hazmat.primitives.ciphers.aead.AESGCM`.
- ⚠️ **Kinh nghiệm xương máu**: Khi điều tra sự cố hệ thống, nhật ký ở tầng thấp (Kernel Audit) luôn có độ tin cậy pháp lý cao hơn nhật ký ở tầng cao (App logs).

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Append-Only Remote Logging**: Chuyển tiếp Syslog & Auditd ra SIEM máy chủ tập trung (WORM - Write Once Read Many) để kẻ tấn công chiếm quyền local root cũng không thể làm sai lệch dữ liệu.
- 🔒 **Cryptographic Log Signing**: Triển khai giải pháp ký số chuỗi khối (Forward-Secure Log Integrity) như `systemd-journald-sealed`.
