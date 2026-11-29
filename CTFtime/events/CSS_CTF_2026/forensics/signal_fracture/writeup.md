---
title: "signal_fracture"
ctf_event: "CSS_CTF_2026"
category: "forensics"
difficulty: "Intermediate"
points: 249
date: "2026-09-30"
operator: "r00tK1ngX"
flag: "CSSCTF{fragment_t3ll_th3_st0ry}"
tags: [forensics, pcap, disk_carving, unallocated_space, sqlite, protocol_dissection]
---

# 🚩 [WRITEUP] SIGNAL_FRACTURE (FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Bài thi mô phỏng sự cố trạm chuyển tiếp không gian KBR-17 phát bản tin cấp cứu cuối cùng trong 14 giây trước khi sập hoàn toàn. Tác giả phân mảnh gói tin thành 8 mảnh (`NXFR fragments`) nằm rải rác trên 3 lớp lưu trữ khác nhau: gói tin mạng uplink (PCAP), bộ đệm cache trên phân vùng Linux ext4, và vùng nhớ chưa cấp phát của bộ đệm vòng (Raw Spool Ring Buffer) trên phân vùng thô 0xda. Bằng cách đối chiếu mã băm SHA-256 từ cơ sở dữ liệu `relay.db`, ta khôi phục 8/8 mảnh dữ liệu, giải nén kho lưu trữ `emergency_burst_17.tar.gz` và thu về Flag 249 điểm.

- **Mục tiêu**: Tái thiết lập bản tin cấp cứu hoàn chỉnh từ các mảnh vỡ nhị phân phân tán.
- **Lỗ hổng / Kỹ thuật chính**: Khôi phục dữ liệu đã bị xóa (Unallocated Space Carving) từ raw ring buffer, mổ xẻ giao thức nhị phân độc quyền (`NXFR`), và khử nhiễu gói tin mạng bị lỗi retry bằng mã băm kiểm tra tính toàn vẹn (Integrity Verification).
- **Điểm số**: 249 PTS.

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage Ban Đầu (File & Artifact Triage)
Kho lưu trữ `Signal_Fracture.zip` cung cấp 2 tệp tin chính:
1. `KBR17_relay.img` (64 MB): Tệp ảnh đĩa MBR với 2 phân vùng:
   - **Partition 1 (Linux Ext4)**: Bắt đầu từ sector 2048 (offset `0x100000`).
   - **Partition 2 (Non-FS Data 0xda)**: Bắt đầu từ sector 53248 (offset `0x1A40000`), dung lượng 32 MB đóng vai trò là raw spool ring buffer.
2. `KBR17_uplink.pcap` (5.2 KB): Bản ghi bắt gói tin mạng qua cổng UDP 4711.

### B. Mổ Xẻ Giao Thức NXFR & Cơ Sở Dữ Liệu
Trên phân vùng 1 của đĩa cứng, ta trích xuất được tài liệu đặc tả `/opt/nexus/docs/fragment-format.txt`:
```text
Offset  Size  Field
0x00    4     magic = NXFR (0x4E584652)
0x04    4     session_id (uint32 BE: 0x6E2C17A9)
0x08    2     sequence (uint16 BE: 0 đến 7)
0x0A    2     total_fragments (uint16 BE: 8)
0x0C    4     payload_length (uint32 BE)
0x10    4     payload_crc32 (uint32 BE)
0x14    ...   payload bytes
```

Đồng thời, cơ sở dữ liệu SQLite tại `/var/lib/nexus/scheduler/relay.db` lưu trữ bảng đối chiếu chuẩn:
- Mọi mảnh tin của phiên `6E2C17A9` đều có `expected_sha256` tính trên phần dữ liệu payload (không tính header 20 byte).
- Trạng thái các mảnh:
  - `seq 1, 4`: Trạng thái `RESIDENT` trong `/var/cache/nexus/objects/*.blob`.
  - `seq 3, 6, 7`: Trạng thái `UPLINK / RETRIED` trong file PCAP.
  - `seq 0, 2, 5`: Trạng thái `PURGED` đã bị xóa chỉ mục logic khỏi spool ring.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu sâu sắc người ra đề nghĩ gì khi thiết kế bài toán này và họ muốn dạy ta bài học gì.*

### 🎯 1. Tác Giả Muốn Tôi Học Được Gì? (Intended Pedagogical Goal)
- **Tư duy Điều tra Đa Nguồn (Multi-Source Digital Forensics)**: Trong các sự cố an ninh mạng hoặc thảm họa hạ tầng thực tế, dữ liệu không bao giờ nằm nguyên vẹn ở một nơi. Tác giả muốn người chơi phải biết kết hợp linh hoạt giữa:
  1. *Network Forensics*: Khai thác gói tin bắt được trên đường truyền.
  2. *Filesystem Forensics*: Tìm kiếm tài liệu đặc tả, log và cache còn sót lại trên hệ thống tệp.
  3. *Raw Memory / Disk Carving*: Quét sâu vào các vùng nhớ thô (unallocated space, raw ring buffer) để khôi phục dữ liệu đã bị xóa chỉ mục.
- **Xác thực toàn vẹn bằng Hash (Cryptographic Verification as Source of Truth)**: Trong môi trường mạng nhiễu hoặc có truyền lại (retry), dữ liệu bị trùng lặp hoặc hỏng hóc. Tác giả muốn người chơi hiểu tầm quan trọng của việc dùng mã băm SHA-256 từ database đáng tin cậy để làm trọng tài phân xử mảnh nào là mảnh xịn, mảnh nào là rác.
- **Cơ chế xóa logic vs Xóa vật lý (Logical Deletion vs Physical Wiping)**: Khi một hệ thống "purge" dữ liệu, thông thường nó chỉ xóa con trỏ chỉ mục (index/metadata), còn các khối nhị phân trên đĩa vẫn tồn tại nguyên vẹn cho đến khi bị ghi đè.

### 🕳️ 2. Bẫy Tâm Lý & Rabbit Holes (Tác Giả Đã Gài Bẫy Ta Ở Đâu?)
- **Bẫy 1: Duplicate Fragment 6 trong PCAP**: Trong file `KBR17_uplink.pcap`, có 2 gói tin cho `seq 6` (Packet 9 và Packet 10). Nếu người chơi chỉ lấy gói tin đầu tiên xuất hiện hoặc lấy bừa một bản tin, file nén sẽ bị hỏng CRC32 và không thể giải nén `tar.gz`! Chỉ có Packet 10 mới có SHA-256 khớp với `relay.db` (`fa9dbecb...`).
- **Bẫy 2: Lầm tưởng dữ liệu đã mất vĩnh viễn**: Trong file `transfer.log` và `relay.db`, các mảnh 0, 2, 5 được ghi rõ trạng thái `PURGED`. Người chơi thiếu kinh nghiệm sẽ nghĩ rằng dữ liệu đã biến mất và cố gắng bruteforce nội dung. Tuy nhiên, đọc kỹ `maintenance.txt` sẽ thấy: *"purging removes its index but does not immediately zero old records"*.
- **Bẫy 3: Phân vùng Partition 2 (Non-FS Data 0xda)**: Phân vùng này không thể mount bằng lệnh `mount` thông thường vì nó là raw block storage không có filesystem. Người chơi phải dùng kỹ thuật carving trực tiếp dựa trên magic bytes `NXFR`.

### ⚡ 3. Intended Solve vs Unintended Solve
- **Intended Solve**: Trích xuất tài liệu protocol và `relay.db` từ phân vùng 1. Viết script Python quét magic `NXFR` trên cả file PCAP và Partition 2 của disk image, bóc tách payload, kiểm tra mã băm SHA-256 đối chiếu với database, ghép 8 mảnh theo đúng thứ tự 0..7 và giải nén tar.gz để lấy flag.
- **Unintended Solve**: Không thể giải tắt vì không thể đoán được nội dung bên trong file nén nếu thiếu bất kỳ mảnh nào trong số 8 mảnh.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Bước 1: Trích Xuất File Hệ Thống Từ Partition 1
Dùng `fls` và `icat` (The Sleuth Kit) để đọc phân vùng Linux:
```bash
# Liệt kê tệp tin trên partition 1 (offset sector 2048)
fls -o 2048 -r src/KBR17_relay.img

# Trích xuất tài liệu protocol, log và database
icat -o 2048 src/KBR17_relay.img 28 > fragment-format.txt
icat -o 2048 src/KBR17_relay.img 27 > relay.db
```

### Bước 2: Truy Vấn Cơ Sở Dữ Liệu Lấy Danh Sách Băm Chuẩn
```bash
sqlite3 -header -column relay.db "SELECT seq, expected_sha256, source_class FROM fragments WHERE session='6E2C17A9' ORDER BY seq;"
```

### Bước 3: Thu Thập Mảnh Từ PCAP & Lọc Bỏ Bản Tin Retry Lỗi
Đọc `KBR17_uplink.pcap`:
- Packet 8: Chứa `seq 3` (SHA-256: `3258da54...`) $\rightarrow$ Khớp.
- Packet 9: Chứa `seq 6` (SHA-256: `a6b0308e...`) $\rightarrow$ Sai mã băm (bản tin lỗi).
- Packet 10: Chứa `seq 6` (SHA-256: `fa9dbecb...`) $\rightarrow$ Khớp!
- Packet 11: Chứa `seq 7` (SHA-256: `a9d2e709...`) $\rightarrow$ Khớp.

### Bước 4: Carve Mảnh Từ Raw Spool Trên Đĩa
Quét toàn bộ chuỗi byte `NXFR` trên `KBR17_relay.img`:
- Tại offset `0x1A40000`: Tìm thấy `seq 0` (SHA-256: `fdde3a6d...`) $\rightarrow$ Khớp.
- Tại offset `0x1D20000`: Tìm thấy `seq 2` (SHA-256: `5cd4fd1f...`) $\rightarrow$ Khớp.
- Tại offset `0x2090000`: Tìm thấy `seq 5` (SHA-256: `27ffcedf...`) $\rightarrow$ Khớp.
- Đồng thời tìm thấy `seq 1` và `seq 4` trong vùng cache của phân vùng 1.

### Bước 5: Ghép Mảnh & Giải Nén
Ghép tuần tự các payload của mảnh 0 đến 7 (tổng cộng 6,725 byte) thành tệp `emergency_burst_17.tar.gz`. Sử dụng `tar -zxvf` trích xuất `final_message.txt` và đọc cờ.

### 💻 PoC / Exploit Script Hoàn Chỉnh (`solve.py`)
```python
#!/usr/bin/env python3
import struct, hashlib, tarfile, io, os, re

BASE_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.join(BASE_DIR, "src")
PCAP_PATH = os.path.join(SRC_DIR, "KBR17_uplink.pcap")
IMG_PATH = os.path.join(SRC_DIR, "KBR17_relay.img")

EXPECTED = {
    0: "fdde3a6dc2c9d43e0bbf21b1e90d1214d5776405397ab54426ff7bb6bec8831d",
    1: "82fc22cae997c805035ef22fd98c260c626c67aaaef45301236bc549897e47ae",
    2: "5cd4fd1f9bdc1360dc272362ee421b4f62f2818c7d68332440042c3e46b8f732",
    3: "3258da54f56a49e79a1719d9145a6cd82691a0d2b10a9a1e8782e9cacf507dc6",
    4: "4e86900e878981dcaec4e63b381395496598282d68f2a63e578350bdccfe7daa",
    5: "27ffcedf5e0e4bbec59c36c662aa1397d729c9a8bcd6005131a048856efb3e58",
    6: "fa9dbecb99768ea4d8470546b270845127278e797e09f71073df7e5658bdabae",
    7: "a9d2e70930248e74b776c1db737637d2e2a354308d216921225216288a94b7d0",
}

def solve():
    frags = {}
    # 1. Thu thập từ PCAP
    with open(PCAP_PATH, "rb") as f:
        f.seek(24)
        while True:
            ph = f.read(16)
            if len(ph) < 16: break
            raw = f.read(struct.unpack("<IIII", ph)[2])
            if len(raw) > 42 and raw[42:46] == b"NXFR":
                p = raw[42:]
                magic, sid, seq, tot, plen, crc = struct.unpack(">4sIHHII", p[:20])
                payload = p[20:20+plen]
                if sid == 0x6E2C17A9 and hashlib.sha256(payload).hexdigest() == EXPECTED.get(seq):
                    frags[seq] = payload

    # 2. Carve từ Disk Image
    with open(IMG_PATH, "rb") as f:
        data = f.read()
    pos = 0
    while True:
        idx = data.find(b"NXFR", pos)
        if idx == -1: break
        if idx + 20 <= len(data):
            magic, sid, seq, tot, plen, crc = struct.unpack(">4sIHHII", data[idx:idx+20])
            payload = data[idx+20:idx+20+plen]
            if sid == 0x6E2C17A9 and len(payload) == plen:
                if hashlib.sha256(payload).hexdigest() == EXPECTED.get(seq) and seq not in frags:
                    frags[seq] = payload
        pos = idx + 4

    assert len(frags) == 8, f"Chưa đủ mảnh! Hiện có: {len(frags)}"
    archive = b"".join(frags[i] for i in range(8))
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        msg = tar.extractfile("final_message.txt").read().decode()
        flag = re.search(r"CSSCTF\{[^}]+\}", msg).group(0)
        print(f"[+] Flag: {flag}")
        return flag

if __name__ == "__main__":
    solve()
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
CSSCTF{fragment_t3ll_th3_st0ry}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

### 🧠 1. Tôi Học Được Gì? (Personal Learning Takeaways)
1. **Kỹ thuật Carving nhị phân trên phân vùng thô (Raw Partition Carving)**: Không bị lệ thuộc vào filesystem của hệ điều hành. Khi biết trước cấu trúc header cố định (`NXFR`), ta có thể quét thẳng trên toàn bộ byte stream của ổ đĩa.
2. **Kỹ năng gỡ lỗi gói tin mạng trùng lặp (Network Deduplication)**: Hiểu rõ cơ chế retransmission trong giao thức mạng UDP/TCP. Khi có bản tin retry, bắt buộc phải dùng cryptographic hash để kiểm tra tính toàn vẹn thay vì giả định gói tin đến sau luôn là đúng.
3. **Kỹ thuật trích xuất tệp nén đa tầng trong bộ nhớ (In-Memory Archive Decompression)**: Sử dụng module `io.BytesIO` kết hợp `tarfile` để giải nén trực tiếp chuỗi byte ghép được mà không cần ghi ra file tạm trên ổ cứng.

### 🛠️ 2. Công Cụ & Script Cải Tiến
- Sử dụng kết hợp bộ công cụ The Sleuth Kit (`fls`, `icat`, `mmls`) để khảo sát nhanh hệ thống tệp và cấu trúc phân vùng ổ đĩa.
- Tự động hóa toàn bộ quy trình từ khâu carve đến giải nén bằng một file Python duy nhất chạy trong chưa đầy 0.5 giây.

### ⚠️ 3. Sai Lầm & Thời Gian Lãng Phí Cần Tránh
- Tránh việc cố gắng sửa file PCAP bằng Wireshark hoặc cố ép Wireshark decode một giao thức độc quyền không được hỗ trợ. Hãy viết script tự bóc tách byte header theo tài liệu đặc tả.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

### 🛡️ 1. Cách Vá Lỗi Triệt Để
- **Xóa an toàn dữ liệu nhạy cảm (Secure Wiping / Sanitization)**: Khi hệ thống thực hiện lệnh `purge` trên bộ đệm hàng đợi, không được chỉ xóa metadata/index mà phải ghi đè các sector chứa dữ liệu nhị phân bằng số `0` (`shred` hoặc `zero-fill`) để ngăn chặn kỹ thuật carving.
- **Mã hóa dữ liệu tại chỗ (Encryption at Rest)**: Toàn bộ dữ liệu nằm trong raw spool ring buffer và object cache phải được mã hóa bằng khóa ngắn hạn được hủy ngay khi phiên truyền dữ liệu kết thúc.

### 🔒 2. Phòng Thủ Nhiều Lớp (Defense-in-Depth)
- **Ký số gói tin (Message Authentication Code - MAC)**: Áp dụng HMAC-SHA256 hoặc Ed25519 trên từng fragment truyền qua mạng để phát hiện và loại bỏ ngay lập tức các gói tin bị biến dạng hoặc giả mạo.
