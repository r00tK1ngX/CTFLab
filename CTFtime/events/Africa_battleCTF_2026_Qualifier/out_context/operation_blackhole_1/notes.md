# 📝 RECON NOTES: operation_blackhole_1 (OUT CONTEXT) — 5 pts

- **Target URL / Host:** offline — chỉ có attachment `CTF1.pcapng` (3,137,400 bytes)
- **Attachment path:** `src/CTF1.pcapng` (SHA256 `acc7bcb50585244b7f374e3402d157b605e9e5ef22f10ba223fce7e98536319b`)
- **Port / Service:** HTTP/1.0 "SimpleHTTP"-style (Python `http.server`) tại `192.168.43.1:8000`
- **Câu hỏi của đề:** *"Analyze CTF1.pcapng and answer the 8 questions. **What is the IP address of the attacking machine?**"*
  (8 câu hỏi được chia cho 5 challenge ẩn `Operation BLACKHOLE 1..5` — mỗi bài 1 câu)
- **Initial Clues:** "Acme Corp bị DDoS tối qua, SOC capture lại traffic" — Author: **Kondo**

## 🔎 Số liệu trinh sát (tshark, có thể tái lập)

```bash
cd src && capinfos CTF1.pcapng
# 7665 packets | 2,878 kB | duration 1060.81s | ETH0 | Kali Linux 7.1.5 (capture host!)
# earliest: 2026-09-17 17:40:33 UTC | latest: 2026-09-17 17:58:14 UTC
# Capture hardware: 11th Gen Intel i7-11800H | Dumpcap 4.6.6
```

| Chỉ số | Giá trị | Lệnh |
| :--- | :--- | :--- |
| Máy tấn công | **192.168.43.128** | `conv,ip` / SYN từ .128 → .1:8000 |
| Nạn nhân (web server) | **192.168.43.1:8000** | 668 SYN/ACK phát ra từ `192.168.43.1:8000` |
| Số kết nối flood | **668** | `tcp.flags.syn==1 && tcp.flags.ack==0` |
| Số request HTTP | **668** GET (617 `/` + 50 `/?debug=N` + 1 `/fichier-inexistant`) | `http.request` |
| Kích thước mỗi response | 3114 bytes (dir listing) / 1 response 404 (460 bytes) | `--export-objects http` |
| Kiểu tấn công | **HTTP flood (Layer-7 DDoS)** — 1 nguồn, UA xoay vòng (Chrome/Firefox/Safari/Opera/Edge/Brave/**DuckDuckBot**) ⇒ dấu hiệu **UFONet**-style | `http.user_agent` |
| Tool phụ | `curl/8.21.0` — dùng cho 52 request, gồm **toàn bộ 50 request `/?debug=1..50`** | `http.user_agent` |
| NTP | .128 ↔ 84.77.195.114 (client/server, 15 cặp) — đồng hồ, **không** phải amplification | `udp.port==123` |

## 🧪 Decoy (bẫy) trong pcap — quan trọng!

Trong **50 request `/?debug=N`** (và 16 request `/`) có header:

```
Referer: http://ctf.local/CTF{UF0N3t_DD0S_4n4lys1s_2026}
```

Chuỗi này **trông y như flag** nhưng **là decoy** — đã test thật:
- BH1 với `CTF{UF0N3t_DD0S_4n4lys1s_2026}` → `Incorrect` (❌)
- 0byte với `CTF{...}` và `battleCTF{UF0N3t_DD0S_4n4lys1s_2026}` → `Incorrect` (❌❌)

⇒ Đây là "flag mồi" để bẫy người chơi copy-paste, đồng thời là dấu vết của event gốc mà pcap được tái sử dụng
("UF0N3t DDoS analysis 2026" — đúng tinh thần category **"out context"**).

## 🎯 Đáp án Q1 (đã phân tích xong, CHƯA được chấm)

- **Attacking machine = `192.168.43.128`**
  - Capture được thực hiện **trên chính máy tấn công**: `Capture oper-sys: Linux 7.1.5+kali-amd64` + hardware i7-11800H.
  - Toàn bộ 668 kết nối + 667 request HTTP xuất phát từ .128; server 192.168.43.1:8000 chỉ trả lời.
  - 84.77.195.114 chỉ là NTP server công cộng (không flood) → không phải attacker.
- Ứng viên flag: `CTF{192.168.43.128}` (theo format trên trang /rules) hoặc `battleCTF{192.168.43.128}` (format legacy).

## ⛔ SỰ CỐ VẬN HÀNH: hết lượt (attempts exhausted)

```
POST /api/v1/challenges/attempt {"challenge_id":1,"submission":"CTF{UF0N3t_DD0S_4n4lys1s_2026}"}
 -> {"status":"incorrect","message":"Incorrect. You have 1 try remaining."}        # lượt 1 (test decoy)
POST ... {"challenge_id":1,"submission":"CTF{192.168.43.128}"}
 -> {"status":"ratelimited","message":"Not accepted. You have 0 tries remaining"}  # lượt 2 BỊ NUỐT, không chấm
GET /api/v1/challenges/1 -> "attempts": 2, "max_attempts": 2, "solved_by_me": false
```

⇒ **BH1 đã bị khoá với account này và flag `CTF{192.168.43.128}` chưa từng được platform chấm.**
⇒ Hệ quả: **BH2–BH5 vẫn `hidden`** (chúng chỉ mở sau khi giải BH1) — không thể chạm tới 40 pts còn lại của series.

**Đề xuất**: xin organizer reset attempts cho challenge id 1 (hợp lệ — chỉ là hỗ trợ kỹ thuật, không phải social-engineer flag),
hoặc coi series BLACKHOLE là "khoá vĩnh viễn" cho account này và dồn vào `0byte` (50 pts, không giới hạn lượt).
