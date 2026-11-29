# KILL CHAIN (misc · 421 TRP · CH 04 The Final Leap · by 7hr!5h)

## Đề bài (nguyên văn, tóm)
L3mOn Corp bắt được một vụ xâm nhập, dump traffic -> capture.pcap. Trong đó có flag 4 phần.
- Chỉ chuỗi dạng `FRAG#=...` là thật. MỌI chuỗi `L3m0n{...}` đầy đủ đều là DECOY (đúng 5 cái).
- Mảnh thứ 4 "chưa từng được ghi xuống đĩa" — lấy từ instance checkpoint đang chạy.
- Instance: POST /assemble part1/part2/part3 (giá trị FRAG1..3 không kèm tiền tố) -> trả `flag`.

## Dữ kiện đo được
capture.pcap 17,036 B · 25 frame · 5 DNS + 1 phiên HTTP (10.10.0.5:49555 -> 93.184.216.34:80,
GET /assets/badge.jpg, Host: cdn.l3m0n-corp.net, UA: l3m0n-fetch/1.0).

### Lớp 1 — DNS exfil (base32, label A-Z2-7)
Giải lần lượt 4 query đầu (mỗi label 16 ký tự = 10 byte):
  IZJECRZRHUZTENZZ -> "FRAG1=3279"
  GA2TGZB3KNKEKR2L -> "053d;STEGK"
  IVMT23BTNUYG4X3Q -> "EY=l3m0n_p"
  GBWGYMLOGR2DA4Q -> "0ll1n4t0r"
Ghép lại: `FRAG1=3279053d;STEGKEY=l3m0n_p0ll1n4t0r`
Query thứ 5 (label dài, subdomain telemetry) -> `L3m0n{dns_b34c0n_d3c0y}` = DECOY.

### Lớp 2 — stego trong ảnh (steghide)
badge.jpg (480x300) giấu payload bằng steghide với passphrase = STEGKEY:
  steghide extract -sf badge.jpg -p l3m0n_p0ll1n4t0r  -> stage2_payload.txt
  -> FRAG2=355c17fc

### Lớp 3 — file appended (ZIP sau EOI của JPEG, offset 11560)
  binwalk badge.jpg -> Zip archive: agent (ELF x86-64, 16168 B) + agent_note.txt
agent_note: "./agent <unlock-token>", token = FRAG2, chạy ra FRAG3.
  ./agent 355c17fc -> access granted. FRAG3=a70d53d0

### Lớp 4 — checkpoint trực tiếp (instance)
  POST https://<instance>/assemble -d part1=3279053d -d part2=355c17fc -d part3=a70d53d0
  -> {"flag":"L3m0n{3279053d355c17fca70d53d0126cbaa2}","frag4":"126cbaa2","ok":true}
Flag = 4 mảnh hex nối liền trong wrapper (FRAG4=126cbaa2 chỉ tồn tại server-side).

## Đúng 5 decoy (đã liệt kê đủ, không đoán)
1. L3m0n{dns_b34c0n_d3c0y}                    (DNS query 5, base32)
2. L3m0n{h34d3r_h0n3yp0t_ch4ff}               (HTTP request header X-Debug-Flag)
3. L3m0n{3x1f_1s_th3_f1rst_pl4c3_th3y_l00k}   (EXIF UserComment của badge.jpg)
4. L3m0n{cl13nt_s1d3_c0mm3nt_d3c0y}           (HTML comment trên trang instance /)
5. L3m0n{str1ngs_gr3p_w0nt_s4v3_y0u}          (literal string nhúng trong binary agent)

## Nộp bài (bằng chứng server-side)
POST /api/v1/challenges/attempt {"challenge_id":131,"submission":"L3m0n{3279053d355c17fca70d53d0126cbaa2}"}
 -> {"success":true,"data":{"status":"correct","message":"Correct","l3mon":{"value":431,"solves":60}}}
GET /api/v1/challenges/131 -> solved_by_me=true, attempts=1, value=421
GET /api/v1/users/me -> score 4056 -> 6649 sau khi solve, place 83rd
