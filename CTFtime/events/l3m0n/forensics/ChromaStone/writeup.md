---
title: "ChromaStone"
ctf_event: "l3m0n"
category: "forensics"
difficulty: "Easy"
points: 0
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{1f8abb7f1a399867dbafb7750bfd787a}"
tags: [forensics, fat16, deleted-file-recovery, xor]
---

# 🚩 [WRITEUP] ChromaStone (FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Phục hồi file bị xóa trên hệ thống tập tin FAT16 (`omnitrix_backup.img`), trích xuất quy tắc sinh khóa từ `config.json`, và giải mã luồng XOR của `tetrax_shard.dat` để lấy flag.
- **Mục tiêu**: Điều tra bản sao lưu khẩn cấp `omnitrix_backup.img`, tái dựng vụ phá hoại và khôi phục thông tin tọa độ/mã ủy quyền Chromastone crystal.
- **Lỗ hổng / Kỹ thuật chính**: `FAT16 Deleted File Recovery` (`0xE5` directory entry marking without cluster wiping) + `XOR-stream decryption`.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (File & Filesystem Inspection)
```bash
unzip -o src/omnitrix_backup.zip
file src/omnitrix_backup.img
fsstat src/omnitrix_backup.img
fls -r -l src/omnitrix_backup.img
```
- `omnitrix_backup.img` là disk image FAT16 (`33,554,432` bytes = 32 MiB), volume label `PLUMBER01`, 512 bytes/sector, 4 sectors/cluster (2048 bytes/cluster).
- `fls` hiển thị:
  - 20 file hoạt động của Group 1 và Group 4, cùng `app.log` (inode 63) và `config.json` (inode 65).
  - 11 file bị đánh dấu xóa (`*`) thuộc Group 3, nổi bật là `tetrax_shard.dat` (inode 44, `1280` bytes) và `_evin_11.dat` (inode 62, `473` bytes).

### B. Mổ Xẻ Dữ Liệu Log & Cấu Hình
- `icat src/omnitrix_backup.img 63` (`app.log`) xác nhận traitor **Kevin 11** đã phá hủy đường truyền Group 2 và xóa toàn bộ 11 file Group 3 bằng lệnh xóa FAT chuẩn (không ghi đè cluster), đồng thời chỉ rõ `tetrax_shard.dat` chứa thông tin mật đã mã hóa XOR.
- `icat src/omnitrix_backup.img 65` (`config.json`) cung cấp công thức khóa:
  - `stolen_artifact`: `"Chromastone-Crystal"`
  - `origin_planet`: `"Petropia"`
  - `algorithm`: `"XOR-stream"`
  - `key_derivation`: `"concat(stolen_artifact, origin_planet) — no separator, no hashing"` -> `Chromastone-CrystalPetropia`

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
- 🎯 **Ý đồ cốt lõi của tác giả**:
  - Dẫn dắt người chơi đi qua quy trình điều tra đĩa cơ bản: kiểm tra log (`app.log`), đọc cấu hình (`config.json`), nhận diện cơ chế xóa file trên FAT16 (byte đầu tiên của directory entry đổi thành `0xE5`, bảng FAT bị xóa chain nhưng nội dung raw cluster vẫn nguyên vẹn).
  - Kết hợp bước giải mã nhẹ (`XOR-stream`) sử dụng thông số ngữ cảnh trong file cấu hình.
- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - 20 file Group 1/4 và 10 file Group 3 còn lại đóng vai trò lore/context (chỉ ra tàu `ARV-Null-7`, sector `7-G` ở `Anur System` và lời thú tội trong `_evin_11.dat`), không chứa flag trực tiếp.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)
1. **Bước 1**: Liệt kê các entry kể cả file đã xóa với `fls -r -l omnitrix_backup.img`, xác định `tetrax_shard.dat` ở inode `44` (size `1280` bytes).
2. **Bước 2**: Trích xuất dữ liệu cluster của `tetrax_shard.dat` bằng `icat omnitrix_backup.img 44` (hoặc đọc thẳng cluster `22` / sectors `244..246`).
3. **Bước 3**: Ghép khóa `Chromastone-CrystalPetropia` từ `config.json` và XOR lặp lại theo độ dài khóa lên `1280` byte ciphertext để đọc báo cáo của Tetrax Shard và trích xuất flag.

### 💻 PoC / Exploit Script Hoàn Chỉnh
Xem chi tiết tại [solve.py](./solve.py) (tự động parse FAT16 BPB/root directory, đọc `config.json`, phục hồi `tetrax_shard.dat` và giải mã flag không cần công cụ ngoài).

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
L3m0n{1f8abb7f1a399867dbafb7750bfd787a}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật**: Trên FAT16, thao tác xóa file thông thường chỉ thay byte đầu tên file ngắn bằng `0xE5` (và giải phóng FAT cluster entries), trong khi raw data trên Data Area vẫn tồn tại đến khi bị ghi đè. Với file nhỏ hơn 1 cluster (hoặc không phân mảnh), chỉ cần `start_cluster` và `size` trong directory entry là khôi phục nguyên vẹn 100%.
- 🛠️ **Công cụ**: `fls`, `istat`, `icat` (The Sleuth Kit) hoặc parser Python `struct` trực tiếp lên FAT16 BPB/Root Directory.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Secure Deletion**: Khi cần tiêu hủy dữ liệu nhạy cảm trên media lưu trữ, phải ghi đè trực tiếp cluster dữ liệu (zero-fill / random overwrite) trước khi unlink hoặc dùng full-disk encryption (LUKS/BitLocker) với key erasure.
- 🔒 **Quản lý khóa**: Không lưu công thức/nguồn sinh khóa đối xứng ngay trong cùng phân vùng backup dạng plaintext (`config.json`).
