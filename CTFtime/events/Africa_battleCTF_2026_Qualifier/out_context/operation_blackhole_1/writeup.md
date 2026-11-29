---
title: "operation_blackhole_1"
ctf_event: "Africa_battleCTF_2026_Qualifier"
category: "out context"
difficulty: "Easy"
points: 5
date: "2026-10-05"
operator: "r00tK1ngX"
flag: ""
tags: [out_context, forensics, pcap, ddos, http-flood]
---

# 🚩 [WRITEUP] operation_blackhole_1 (OUT CONTEXT) — 5 pts ⚠️ ATTEMPTS EXHAUSTED

> **Trạng thái:** phân tích XONG, đáp án Q1 đã chốt, nhưng **flag chưa từng được platform chấm** vì hết lượt.
> **Kết quả ròng:** ❌ chưa có điểm cho BH1 → **BH2–BH5 (40 pts) vẫn bị khoá (state: hidden)**.

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
- **Đề bài**: *"Our subsidiary, Acme Corp, was hit by a DDoS attack last night. The SOC team captured the network traffic during the incident. Objective: Analyze CTF1.pcapng and answer the 8 questions. What is the IP address of the attacking machine?"* — **Author: Kondo**.
- **Nhiệm vụ**: đọc file `CTF1.pcapng` (offline) và trả lời câu hỏi.
- **Đáp án Q1 (đã xác minh độc lập bằng tshark)**: **`192.168.43.128`** — máy tấn công (Kali box chạy UFONet-style HTTP flood).
- **Flag ứng viên**: `CTF{192.168.43.128}` (theo format ghi trên trang /rules) — **chưa được chấm nên chưa thể xác nhận**.
- **Bẫy lớn**: trong traffic có một chuỗi `CTF{UF0N3t_DD0S_4n4lys1s_2026}` nằm ở header `Referer` — **là decoy**, đã test và bị từ chối.

---

## 02. TRINH SÁT & MỔ XẺ (RECON & ROOT CAUSE ANALYSIS)
### A. Triage file
```bash
capinfos src/CTF1.pcapng
# 7665 packets / 2,878 kB / duration 1060.81s / iface eth0
# Capture oper-sys:  Linux 7.1.5+kali-amd64      <-- capture chạy TRÊN máy attacker (Kali)
# Capture hardware:  11th Gen Intel i7-11800H @ 2.30GHz (SSE4.2)
# Capture app:       Dumpcap (Wireshark) 4.6.6
# Earliest: 2026-09-17 17:40:33 UTC  | Latest: 2026-09-17 17:58:14 UTC
# SHA256: acc7bcb50585244b7f374e3402d157b605e9e5ef22f10ba223fce7e98536319b
```

### B. Số liệu quyết định (tất cả tái lập được)
```bash
tshark -r CTF1.pcapng -q -z conv,ip
#   192.168.43.128 <-> 192.168.43.1   4012 → 3344 frames
#   192.168.43.128 <-> 84.77.195.114    15 <-> 15  (NTP, không phải flood)
tshark -r CTF1.pcapng -Y "tcp.flags.syn==1 && tcp.flags.ack==0" -T fields -e ip.src -e ip.dst -e tcp.dstport | sort | uniq -c
#   668  192.168.43.128 -> 192.168.43.1  8000        <-- 668 kết nối flood
tshark -r CTF1.pcapng -Y "tcp.flags.syn==1 and tcp.flags.ack==1" -T fields -e ip.src -e tcp.srcport | sort | uniq -c
#   668  192.168.43.1:8000                            <-- nạn nhân trả lời
tshark -r CTF1.pcapng -Y "http.request" -T fields -e ip.src -e http.host -e http.request.uri -e http.user_agent | ...
#   668 request HTTP, TẤT CẢ từ 192.168.43.128 (617 "/" + 50 "?debug=N" + 1 "/fichier-inexistant" -> 404)
#   UA xoay vòng: Chrome/Firefox/Safari/Opera/Edge/Brave/DuckDuckBot-Https/1.1  ← dấu hiệu UFONet
#   Nhóm riêng: 50 request /?debug=1..50 với UA curl/8.21.0
```

### C. Diễn giải hiện trường
- **Nạn nhân**: `192.168.43.1:8000` chạy một HTTP server kiểu `python -m http.server` (HTTP/1.0, `SimpleHTTP`),
  lộ ra **directory listing của một profile Windows** (`.claude/`, `.ssh/`, `AppData/`, `OneDrive/`, `OpenVPN/`,
  `advanced_ip_scanner_*.bin`, `comptes-portail.csv`, `NTUSER.DAT`, `Menu Démarrer/`…).
- **Máy tấn công**: `192.168.43.128` — phát 668 kết nối TCP + 667 request (UA xoay vòng) → **HTTP flood tầng ứng dụng (L7 DDoS)**.
  UA `DuckDuckBot-Https/1.1` + `curl/8.21.0` + iface `eth0` trên Kali là chữ ký của công cụ **UFONet** (open-redirect/L7 flood).
- **Nhiễu nền**: SSDP (45), mDNS (20), LLMNR (8), DHCP (6), BROWSER (1), DNS (2) — mạng LAN gia đình/hotspot.
- **NTP** tới `84.77.195.114` chỉ là đồng bộ giờ phía attacker (client→server, 15 cặp) → **không** phải NTP amplification.

### D. Decoy (bẫy) — quan trọng nhất của bài
```
Referer: http://ctf.local/CTF{UF0N3t_DD0S_4n4lys1s_2026}
```
Xuất hiện ở **66 request** (50 × `/?debug=N` + 16 × `/`). Đây là "flag mồi" để bẫy copy-paste, đồng thời là dấu vết
event gốc mà pcap được tái sử dụng ("UF0N3t DDoS analysis 2026") — đúng tinh thần category **out context**.

Bằng chứng đã test thật (từ chối):
```
BH1    + CTF{UF0N3t_DD0S_4n4lys1s_2026}          -> {"status":"incorrect"}   ❌
0byte  + CTF{UF0N3t_DD0S_4n4lys1s_2026}          -> {"status":"incorrect"}   ❌
0byte  + battleCTF{UF0N3t_DD0S_4n4lys1s_2026}    -> {"status":"incorrect"}   ❌
```
Kiểm tra thêm (loại trừ covert channel hợp lý): không có dữ liệu ẩn ở `ip.id`, `tcp.options.timestamp.tsval`,
kích thước payload (667×3114 B + 1×460 B), hay User-Agent — chỉ 1 chuỗi flag duy nhất trong toàn bộ pcap:
```bash
strings -n 4 CTF1.pcapng | grep -oE "[A-Za-z0-9_]*CTF\{[^}]*\}" | sort | uniq -c
#   50 CTF{UF0N3t_DD0S_4n4lys1s_2026}
```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
- 🎯 **Ý đồ**: chia pcap thành **8 câu hỏi ↔ 5 challenge** (`Operation BLACKHOLE 1..5`) để "nhai" người chơi qua toàn bộ workflow
  SOC: attacker IP → victim IP/port → loại attack → số request → tool → timestamp → (…) → flag.
  BH1 = câu dễ nhất (5 pts) làm cửa vào.
- 🧱 **Ràng buộc**: pcap chỉ có **một** artifact; mọi challenge trong series dùng chung `CTF1.pcapng` ⇒ category "out context" = bài warm-up đa phần.
- 🕳️ **Bẫy tâm lý**:
  1. **Flag mồi trong `Referer`** (đã phân tích ở trên) — ai không tỉnh sẽ submit và mất 1 lượt.
  2. **`?debug=1..50` brute-force** từ `curl/8.21.0`: trông như "có endpoint ẩn trả flag" nhưng 667/668 response giống nhau
     (md5 `398ae7dba19ff7a51fadfe0f9ec10fc1`), chỉ 1 response khác (`/fichier-inexistant` → 404 460 B).
  3. **NTP tới IP public 84.77.195.114** dễ bị đọc nhầm thành "attacker bên ngoài" — thực chất chỉ là đồng bộ giờ.
- ⚡ **Intended solve**: đọc pcap, `conv,ip` + SYN stats → chốt `192.168.43.128`; expect flag dạng `CTF{192.168.43.128}`.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP) & ⛔ SỰ CỐ
```bash
cd out_context/operation_blackhole_1/src
capinfos CTF1.pcapng                      # 1) tổng quan + xác định host capture (Kali)
tshark -r CTF1.pcapng -q -z conv,ip       # 2) ai nói nhiều nhất
tshark -r CTF1.pcapng -Y "tcp.flags.syn==1 && tcp.flags.ack==0" -T fields -e ip.src -e ip.dst -e tcp.dstport
                                          # 3) 668 SYN từ 192.168.43.128 -> 192.168.43.1:8000
tshark -r CTF1.pcapng --export-objects http,http_objects   # 4) 668 object, 2 md5 duy nhất
strings -n 4 CTF1.pcapng | grep -oE "[A-Za-z0-9_]*CTF\{[^}]*\}" | sort | uniq -c   # 5) lộ decoy
```

### ⛔ Nhật ký submit (bằng chứng thô)
```
POST /api/v1/challenges/attempt {"challenge_id":1,"submission":"CTF{UF0N3t_DD0S_4n4lys1s_2026}"}
  -> {"status":"incorrect","message":"Incorrect. You have 1 try remaining."}      # lượt 1 — test decoy (SAI LẦM)
POST /api/v1/challenges/attempt {"challenge_id":1,"submission":"CTF{192.168.43.128}"}
  -> {"status":"ratelimited","message":"Not accepted. You have 0 tries remaining"} # lượt 2 BỊ NUỐT, không chấm
GET  /api/v1/challenges/1 -> {max_attempts: 2, "attempts": 2, "solved_by_me": false}
```
**Kết luận vận hành**: platform tiêu thụ `max_attempts` lượt *submit* kể cả lượt bị từ chối ⇒ **thực tế chỉ có `max_attempts − 1` lượt được chấm**.
⇒ Đừng bao giờ "thử format" trên challenge có `max_attempts > 0`. Flag `CTF{192.168.43.128}` **chưa hề được kiểm tra**.

---

## 05. CHIẾN LỢI PHẨM & CỜ (FLAG CAPTURE)
```text
# CHƯA CÓ. Ứng viên mạnh nhất (chưa chấm được): CTF{192.168.43.128}
# Biến thể legacy cần thử nếu có lượt: battleCTF{192.168.43.128}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS)
- 🧠 **Forensics**: `conv,ip` + SYN/SYN-ACK stats là cách chia phe attacker/victim nhanh nhất; `capinfos` cho biết *host capture*
  (ở đây là Kali của attacker ⇒ chính là `192.168.43.128`).
- 🧠 **Nhận diện**: UA xoay vòng + `DuckDuckBot` + iface `eth0` + flood L7 = **UFONet**; `curl` hàng loạt = script brute-force.
- ⚠️ **Sai lầm tốn kém nhất**: submit decoy để "test" → mất lượt cuối, và vì BH2–BH5 mở khoá theo BH1 nên mất luôn 40 pts tiềm năng.
- 🛠️ **Tool**: `capinfos`, `tshark -z conv,ip`, `--export-objects`, `md5sum` để nhóm response trùng.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION)
- 🛡️ Với hạ tầng: rate-limit theo IP/UA, cảnh báo khi 1 IP mở >N kết nối/phút tới cùng endpoint; không lộ directory listing
  (`python -m http.server` không bao giờ được chạy trên thư mục home).
- 🔒 Với platform CTF: đặt `max_attempts` theo *lượt được chấm*, và ghi rõ format flag trong từng challenge
  (bài này không ghi format, bài `0byte` ghi `battleCTF{....}` → gây lãng phí lượt).
