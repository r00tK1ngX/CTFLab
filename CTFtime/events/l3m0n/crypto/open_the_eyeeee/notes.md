# 📝 RECON NOTES: OPEN THE EYEEEE!! (crypto) — L3m0nCTF 2026

## 0. Nguồn
- challenge id 44, slug `open_the_eyeeee`, by `justfreakinggood`, Medium, 263 TRP (start 500), 110 solves.
- **Không** có file đính kèm / connection_info / hint (`/api/v1/challenges/44` → files [], hints [], attrs null).
- `/api/v1/challenges/44/solution` tồn tại nhưng trả `{"id": null, "state": "hidden"}` (kể cả với bài đã solved → chỉ mở sau khi giải / khi sự kiện kết thúc).
- Description gốc (giữ nguyên zero-width) lưu tại `src/description_raw.txt`; JSON đầy đủ ở `src/challenge.json`.

## 1. Carrier (đo thật bằng `solve.py`)
```
937 ký tự = 157 emoji + 780 zero-width
emoji : đúng chu kỳ 10  😀🌟🎈🍀🦋🌈🎵🍉🐼✨  lặp 15.7 lần (index == i % 10)  -> KHÔNG mang tin
zw    : U+200B (438), U+200C (342); sau mỗi emoji ĐÚNG 5 ký tự (156 nhóm; emoji cuối không có nhóm)
=> payload = 156 giá trị 5 bit
giá trị 1..18, đủ 18 giá trị, KHÔNG có 0
phân bố: 1:3 2:5 3:9 4:4 5:18 6:11 7:8 8:8 9:12 10:13 11:9 12:7 13:5 14:9 15:16 16:13 17:5 18:1
```
Giá trị A1Z26 (A=1):
```
OKGMOMHQNHCEIIECPLENLCEJNBJFPKEOPNIKOKGMLPAJLJEOKOCIPKEOPAIHJCFELDAFLIEPKNCJPMEQMOBNOOGIOKHOQKFRNEJGPEEIPCIJJFFBOIHEQFFCNFJBPIEEPGIFODGHOJHDQBFGNHJDPGECLJEO
```

## 2. Chẩn đoán thống kê (phần quan trọng nhất)
| chỉ số | dữ liệu | English (156 ký tự) | ngẫu nhiên |
|---|---|---|---|
| IoC unigram | **0.0640** | 0.066 | 0.0556 (đều trên 18) |
| IoC bigram | **0.0037** | 0.0092 | 0.0041 (shuffle cùng multiset) |
| bigram IoC A = V[0::2] (78 ký tự) | **0.0301** | 0.0072 | 0.0058 |
| bigram IoC B = V[1::2] (78 ký tự) | 0.0062 | 0.0072 | 0.0058 |
| match tại shift 24 | 0.273 | 0.07 | 0.05 |

Diễn giải: **unigram giống tiếng Anh** (profile tần suất khớp thứ tự E,T,A,O,I,N…) nhưng **adjacency đúng bằng ngẫu nhiên**
⇒ (a) giá trị là nhãn ký tự của một bản rõ tiếng Anh (≤18 chữ cái khác nhau) **và** (b) đã bị **transposition** — nếu chỉ substitution thuần thì bigram IoC phải ≈ 0.0092.
Thêm: **luồng chẵn A có chu kỳ 12 rất mạnh** (mẫu lặp `NJPEPIOGOHLE`, 32 vị trí lệch; `OGOHQFNJPE` lặp ở vị trí 42 và 66), luồng lẻ B thì không.

## 3. ĐÃ LOẠI TRỪ (thực nghiệm; chấm bằng quadgram: English ≈ −10/ký tự, random ≈ −19)
1. **Frame / polarity / order**: 8-bit (mọi offset 0..7, đảo bit, đảo polarity), 7-bit, 6-bit + bit từ emoji (936 bit = 117 byte), 5-bit + bit emoji, base32/base64 decode, nibble (bỏ 1 trong 5 bit), bit-plane, đảo toàn chuỗi bit → rác.
2. **Base-N**: 156 giá trị là chữ số base 18/19/20/26/32/36 (mọi chiều) → rác.
3. **Ghép cặp**: (V[2k],V[2k+1]) và (V[k],V[k+78]) với +, −, XOR mod 18/19/26/32 → rác; 66/78 cặp khác nhau.
4. **Giá trị = chỉ số chữ cái** (A0/A1, đảo bit trong nhóm, alphabet AZ/ZA/QWERTY/DVORAK/ETAOIN/keyed LEMON/CITRICACID/OPENTHEEYE) + **Caesar 0..25** + **progressive ±1..25** + **Vigenère ±(LEMON, CITRICACID, ACID, CITRUS, THREESTEPSFORWARD, …)** + **XOR key** → không vượt −17.
5. **Cộng/trừ với chỉ số emoji** (a·e + b mod 26, XOR, ±) và **rotate bit theo 3k / 3e** → rác.
6. **Transposition**: stride 2..40 (mọi start + nghịch đảo), rail fence 2..7 (bit-level & symbol-level), columnar 2..30 (xuôi/ngược/serpentine + nghịch đảo), diagonal, route 10/12/13 cột → bigram IoC cao nhất **0.0105 (`stride2` = 2 rail)** so với null-max 0.0061 khi shuffle ⇒ **tín hiệu thật**, nhưng substitution solver trên đó chỉ đạt −14.4/ký tự (solver đã kiểm chứng: giải đúng 74% một ca substitution 156 ký tự đã biết).
7. **Bifid** (period 2..25, square chuẩn + keyed, 8 biến thể thứ tự toạ độ), **Baudot/ITA2**, **ảnh bitmap** 12 chiều rộng → rác.
8. Description không chứa chuỗi `L3m0n{...}` nào (không có decoy).

## 4. TRẠNG THÁI: **CHƯA RA FLAG**
Bằng chứng mạnh nhất hiện có:
- multiset giá trị ≈ phân bố chữ cái tiếng Anh;
- luồng chẵn có chu kỳ 12 (12 = 156/13, cũng có thể là độ dài khoá);
- transposition là chắc chắn (bigram ≈ random);
- ứng viên transposition tốt nhất theo bigram-IoC: `stride2`/2-rail, colmajor 2 cột serpentine.

Hướng đi tiếp (chưa làm, theo thứ tự ưu tiên):
1. **Substitution + columnar transposition giải đồng thời**: annealing trên hoán vị cột (C = 2..20) + bảng thay thế, fitness quadgram — cần solver mạnh hơn (hiện chỉ 74% trên ca biết trước).
2. **Vigenère trên 5-bit** (XOR / add mod 32) với khoá 12 giá trị, hill-climb 12×32 — chu kỳ 12 gợi ý độ dài khoá này.
3. Nếu sự kiện kết thúc: `GET /api/v1/challenges/44/solution` sẽ trả solution chính thức (hiện `state: hidden`).
