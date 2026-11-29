---
title: "echoes_of_the_relay"
ctf_event: "CSS_CTF_2026"
category: "forensics"
difficulty: "Beginner"
points: 33
date: "2026-10-01"
operator: "r00tK1ngX"
flag: "CSSCTF{d3l3t3d_d03snt_m34n_g0n3}"
tags: [forensics, ext4, sleuthkit, file_carving, steganography, zip]
---

# 🚩 [WRITEUP] Echoes of the Relay (FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
- **Tóm tắt mục tiêu**: Điều tra ảnh đĩa hệ thống tập tin Linux ext4 `relay_backup.img` (dung lượng 32MB) thu hồi từ trạm tiếp sóng Kuiper Belt Relay sau sự cố The Severance.
- **Mục tiêu**: Trích xuất bản tin khẩn cấp cuối cùng của nhân viên vận hành NX-17 trước khi trạm bị xóa sạch dấu vết.
- **Lỗ hổng cốt lõi & Phương pháp**:
  - Khi một tập tin bị xóa thông thường trong hệ thống tập tin ext4, chỉ có con trỏ thư mục (directory entry) bị đánh dấu unlinked/inactive, metadata inode và các block dữ liệu gốc trong unallocated space vẫn tồn tại nguyên vẹn.
  - Sử dụng **The Sleuth Kit (TSK)** (`fls -r`) phát hiện tập tin bị xóa tại inode 25: `operator/Documents/emergency_note.txt`.
  - Phục hồi nội dung ghi chú bằng `icat` thu được mật khẩu giải nén: `severance2101` và gợi ý giấu gói tin trong ảnh chuẩn đoán `relay_status.png` (inode 24).
  - Phân tích `relay_status.png` bằng `binwalk` phát hiện kho lưu trữ ZIP được ghép (appended archive steganography) tại offset `19274`.
  - Giải nén gói tin với mật khẩu đã thu hồi trích xuất thành công cờ: `CSSCTF{d3l3t3d_d03snt_m34n_g0n3}`.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu (File Identification)
```bash
file ./src/relay_backup.img
# Linux rev 1.0 ext4 filesystem data, UUID=c5502026-0017-4047-8013-210100000004, volume name "KUIPER_RELAY" (extents) (large files) (huge files)
```

### B. Trinh Sát Cấu Trúc Hệ Thống Tập Tin Bằng Sleuth Kit
Chạy lệnh `fls -r` để liệt kê đệ quy cây thư mục (bao gồm cả các entry đã xóa):
```bash
fls -r ./src/relay_backup.img
```
Kết quả hiển thị:
```text
d/d 11:	lost+found
d/d 12:	LOST
r/r 13:	README.txt
d/d 14:	logs
+ r/r 15:	boot.log
+ r/r 16:	network.log
+ r/r 17:	recovery.log
d/d 18:	operator
+ d/d 19:	Documents
++ r/r 20:	shift_report.txt
++ r/r * 25:	emergency_note.txt
+ d/d 21:	Downloads
++ r/r 22:	diagnostics.txt
+ d/d 23:	Pictures
++ r/r 24:	relay_status.png
V/V 8193:	$OrphanFiles
```
Ký hiệu `*` tại inode 25 chỉ định rõ ràng đây là một tập tin đã bị xoá (`deleted file`).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Tác giả muốn người chơi nắm vững nguyên lý cơ bản của Digital Forensics trên Linux: **"Deleted doesn't mean gone"** (Xoá không đồng nghĩa với biến mất vĩnh viễn).
  - Kết hợp hai kỹ thuật điều tra kinh điển:
    1. **Filesystem Metadata Carving**: Phục hồi inode đã xóa từ ext4 structure.
    2. **File Append Steganography (Polyglot / File Overlay)**: Phát hiện dữ liệu ZIP ẩn sau chunk `IEND` của tập tin hình ảnh PNG.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Các tập tin nhìn thấy được như `shift_report.txt`, `diagnostics.txt`, và các file trong thư mục `logs/` chứa nhiều thông tin giả thuyết về trạng thái trạm tiếp sóng để đánh lạc hướng người chơi nếu chỉ duyệt file thông thường (visible files).
  - Tác giả nhấn mạnh trong mô tả: "Nexus engineers inspected the visible files but found nothing useful" để gợi ý người chơi tìm kiếm các thành phần ẩn hoặc bị xóa.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Trích Xuất Inode Bị Xóa (Inode 25)
Sử dụng công cụ `icat` trong bộ Sleuth Kit để đọc trực tiếp dữ liệu từ inode 25:
```bash
icat ./src/relay_backup.img 25
```
Nội dung ghi chú thu được:
```text
NX-17 PERSONAL NOTE

They are wiping the relay.

I couldn't leave the transmission as a normal file.

I attached the recovery package to the diagnostic image before
the node went offline.

If someone finds this:

    archive password = severance2101

Look beyond what the image viewer shows you.

-NX17
```

### Bước 2: Trích Xuất Tập Tin Hình Ảnh (Inode 24)
Theo gợi ý từ ghi chú, tiến hành trích xuất tập tin ảnh chuẩn đoán `relay_status.png` tại inode 24:
```bash
icat ./src/relay_backup.img 24 > ./src/relay_status.png
```

### Bước 3: Phân Tích Cấu Trúc File & Bóc Tách ZIP Đính Kèm
Quét chữ ký nhị phân bằng `binwalk`:
```bash
binwalk ./src/relay_status.png
```
Kết quả phát hiện cấu trúc ZIP ở cuối file ảnh:
```text
DECIMAL       HEXADECIMAL     DESCRIPTION
--------------------------------------------------------------------------------
0             0x0             PNG image, 960 x 540, 8-bit/color RGB, non-interlaced
41            0x29            Zlib compressed data, default compression
19274         0x4B4A          Zip archive data, encrypted, name: transmission/manifest.txt
19494         0x4C26          Zip archive data, encrypted, name: transmission/core_recovery.txt
```

### Bước 4: Giải Mã Gói Tin Thu Hồi
Sử dụng `7z` với mật khẩu đã tìm thấy `severance2101`:
```bash
7z x -pseverance2101 ./src/relay_status.png -o./src/extracted/
cat ./src/extracted/transmission/core_recovery.txt
```

---

## 05. BẰNG CHỨNG THU PHỤC FLAG (FLAG CAPTURE PROOF)

```text
The Nexus remembers what the filesystem forgets.

CSSCTF{d3l3t3d_d03snt_m34n_g0n3}
```

Flag chính thức:
```text
CSSCTF{d3l3t3d_d03snt_m34n_g0n3}
```

- Trạng thái nộp máy chủ CTFd:
```json
{
  "success": true,
  "data": {
    "status": "correct",
    "message": "Correct"
  }
}
```

---

## 06. TÔI HỌC ĐƯỢC GÌ? (LESSONS LEARNED)
1. **Quy trình chuẩn điều tra Disk Image**:
   - Bước 1: Liệt kê toàn bộ metadata bảng inode bằng `fls -r` (chú ý cờ `*` chỉ định deleted files).
   - Bước 2: Carve dữ liệu từ inode bằng `icat`.
   - Bước 3: Kiểm tra phần dư/dữ liệu nối thêm (`file overlays`) trong các file media bằng `binwalk`.
2. **Hiểu bản chất lệnh xóa trong hệ điều hành**: Xóa một tập tin trong Linux (`rm`) thông thường chỉ giảm link count của inode về 0 và đưa các block vào danh sách unallocated block. Trừ khi các block bị ghi đè (overwritten) hoặc sử dụng các công cụ secure erase (`shred`, `srm`), dữ liệu vẫn có thể phục hồi toàn vẹn 100%.

---

## 07. BIỆN PHÁP KHẮC PHỤC & PHÒNG THỦ (REMEDIATION & DEFENSIVE ENGINEERING)
- **Xóa dữ liệu an toàn (Secure Data Sanitization)**:
  - Khi loại bỏ thiết bị lưu trữ hoặc muốn xoá vĩnh viễn dữ liệu nhạy cảm, sử dụng các công cụ ghi đè ngẫu nhiên nhiều lần như `shred -u -z -n 3 <file>` hoặc ghi đè toàn bộ phân vùng bằng `/dev/urandom`.
- **Mã hoá toàn bộ đĩa (Full Disk Encryption - FDE)**:
  - Triển khai LUKS/dm-crypt để mã hoá toàn bộ block device. Khi hệ thống tắt, toàn bộ dữ liệu (cả các block đã xóa chưa ghi đè) đều ở trạng thái ciphertext không thể đọc được nếu không có khóa master key.
