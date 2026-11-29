# KILL CHAIN — L3m0nCTF 2026 (Misc, 421 TRP)

**Flag:** `L3m0n{3279053d355c17fca70d53d0126cbaa2}`
**Tác giả:** 7hr!5h · **Channel:** CH 04 The Final Leap · **Solves:** 64 · **Attempts:** 1

## Ý tưởng
Một flag bị chẻ 4 mảnh, rải qua 4 kênh khác nhau của kill chain: DNS exfil -> stego ảnh ->
binary nhúng trong file -> checkpoint trực tiếp. Mảnh 4 không tồn tại trên đĩa, chỉ server
ghép ra khi nhận đủ FRAG1..FRAG3.

## Chuỗi khai thác (đo thật)

### 1. DNS tunneling -> FRAG1 + khóa stego
capture.pcap chỉ có 25 frame. 4 query DNS đầu mang label base32 (16 ký tự = 10 byte):

```
IZJECRZRHUZTENZZ -> FRAG1=3279
GA2TGZB3KNKEKR2L -> 053d;STEGK
IVMT23BTNUYG4X3Q -> EY=l3m0n_p
GBWGYMLOGR2DA4Q -> 0ll1n4t0r
```
Ghép: `FRAG1=3279053d` + `STEGKEY=l3m0n_p0ll1n4t0r`. Query thứ 5 là decoy.

### 2. Stego ảnh -> FRAG2
`GET /assets/badge.jpg` (480x300) từ cdn.l3m0n-corp.net. Payload steghide, passphrase = STEGKEY:

```bash
steghide extract -sf badge.jpg -p l3m0n_p0ll1n4t0r -f   # -> stage2_payload.txt
# FRAG2=355c17fc
```

### 3. File appended trong JPEG -> FRAG3
```
binwalk badge.jpg
11560 0x2D28 Zip archive: agent (ELF x86-64, 16168 B)
14314 0x37EA Zip archive: agent_note.txt
```
agent yêu cầu unlock-token = FRAG2:
```bash
./agent 355c17fc     # access granted. FRAG3=a70d53d0
```

### 4. Checkpoint trực tiếp -> flag
```bash
curl -s https://<instance>/assemble -d part1=3279053d -d part2=355c17fc -d part3=a70d53d0
# {"flag":"L3m0n{3279053d355c17fca70d53d0126cbaa2}","frag4":"126cbaa2","ok":true}
```

## Vì sao không bị decoy lừa
Đề nói rõ: chỉ `FRAG#=` là thật, mọi `L3m0n{...}` đầy đủ là decoy. Đã đối chiếu đúng 5 cái:
DNS (`dns_b34c0n_d3c0y`), header (`h34d3r_h0n3yp0t_ch4ff`), EXIF (`3x1f_1s_th3_f1rst...`),
HTML comment của instance (`cl13nt_s1d3_c0mm3nt_d3c0y`), string trong binary
(`str1ngs_gr3p_w0nt_s4v3_y0u`). Flag thật là 4 mảnh hex 8 ký tự nối liền, không phải câu chữ.

## Bài học
- PCAP nhỏ (17 KB) mà vẫn 4 tầng: luôn chạy phổ thông tin trước (io,phs + strings) rồi mới đào.
- Exfil DNS kiểu base32: label 16 ký tự luôn là bội số 10 byte, giải thẳng bằng base64.b32decode.
- Steghide cần passphrase nằm ở kênh khác (ở đây là DNS) — thử passphrase "trông như khóa" trước khi brute.
- Payload thật nằm sau EOI của JPEG; `binwalk`/`foremost` bắt ngay, đừng chỉ nhìn pixel.
