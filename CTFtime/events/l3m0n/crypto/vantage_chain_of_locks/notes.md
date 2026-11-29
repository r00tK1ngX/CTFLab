# 📝 RECON NOTES: vantage_chain_of_locks (CRYPTO) — L3m0nCTF 2026

## 0. Nguồn & truy cập
- Challenge id **66**, tên `The Vantage Signal — Chain of Locks`, Crypto, dynamic TRP
  (312 → 296 TRP lúc nộp), 98 solves khi bắt đầu / 102 khi nộp, chưa solved_by_me.
- Board: `https://play.l3m0nctf.xyz/board/the_vantage_signal_chain_of_locks`
- 1 file: `src/challenge.txt` (3818 B) — 1 trang brief + 7 lock.
- Lưu ý: id **41** `The Vantage Signal` là bài KHÁC (413 TRP, chưa giải) — dễ nhầm tên.

## 1. Luật chơi của chain
- Alphabet duy nhất cho cả 7 lock: `abcdefghijklmnopqrstuvwxyz0123456789` (36 ký tự, `a`..`9`).
- Plaintext của lock thứ n **là key** của lock thứ n+1. Không có key ẩn ngoài chain.
- Grid 6x6 (row/col 1-6) cho lock 1:
  ```
  row1 abcdef   row2 ghijkl   row3 mnopqr
  row4 stuvwx   row5 yz0123   row6 456789
  ```

## 2. Giải từng lock (đã đối chiếu chéo: 6 key đều là từ thiên văn → chain đúng)

### Lock 1 — Polybius 6x6, no key
`13 33 31 15 42` → (1,3)(3,3)(3,1)(1,5)(4,2) = **comet**

### Lock 2 — Vigenère 36 ký tự, key = comet
`R8XWTT` → **pulsar**
```
R(17)-c(2)=15=p ; 8(34)-o(14)=20=u ; X(23)-m(12)=11=l
W(22)-e(4)=18=s ; T(19)-t(19)=0=a   ; T(19)-c(2)=17=r
```

### Lock 3 — Caesar 36, shift = len("pulsar") = 6
`TKH0RG` − 6 → **nebula**
```
T(19)-6=13=n ; K(10)-6=4=e ; H(7)-6=1=b ; 0(26)-6=20=u ; R(17)-6=11=l ; G(6)-6=0=a
```

### Lock 4 — XOR hex với key ASCII "nebula" (lặp)
`1f1003060d13 ^ "nebula"` → **quasar**
```
1f^6e=q 10^65=u 03^62=a 06^75=s 0d^6c=a 13^61=r
```

### Lock 5 — Columnar transposition, keyword = quasar
`TOMREE`, kw `quasar` → thứ tự cột sort: `[2,4,0,5,3,1]` (a,a,q,r,s,u; tie-break theo index)
```
ct:  T O M R E E     ->  col2=T col4=O col0=M col5=R col3=E col1=E
pt:  M E T E O R     = METEOR
```
(Đây là chỗ dễ sai nhất: ciphertext viết HOA nhưng key dùng HOA/thường không quan trọng vì
alphabet case-insensitive; plaintext đúng là `meteor`, không phải "metoer".)

### Lock 6 — Affine mod 36
- `a = shift(L3) - 1 = 6 - 1 = 5` → `a_inv = 29` (5·29 = 145 ≡ 1 mod 36)
- `b = sum(vị trí alphabet của "meteor") mod 36 = (12+4+19+4+14+17) % 36 = 70 % 36 = 34`
- `QC120R8LCVK`, `p = 29·(c − 34) mod 36` → **singularity**

### Lock 7 — Vigenère 36 với key = singularity
`O9LGMH3SNU0I8QHRKAMDPZMHKILP5KAX` → `618a263bfbc00db79a556b497c1e532e` (32 hex)

## 3. Flag
```
L3m0n{618a263bfbc00db79a556b497c1e532e}
```

## 4. Nộp & xác nhận (server-side)
```
POST /api/v1/challenges/attempt  {"challenge_id":66,"submission":"L3m0n{618a263bfbc00db79a556b497c1e532e}"}
-> {"success":true,"data":{"status":"correct","message":"Correct",
    "l3mon":{"value":296,"solves":102,...}}}      HTTP 200
```

## 5. Ghi chú / bẫy
- Không có "hidden key" thật: mọi key là plaintext của lock trước → nếu ra một key không phải
  từ tiếng Anh (vd "metoer") thì gần như chắc chắn sai convention, phải thử hướng cột khác.
- Lock 3 shift = **độ dài** key trước (6), không phải giá trị; lock 6 `a = shift − 1` tức 5,
  và `b` tính từ **key liền trước** (meteor), không phải key gốc.
- `0` trong "TKH0RG"/"QC120R8LCVK" là chữ số zero (vị trí 26), không phải chữ O — dễ nhầm khi
  copy từ PDF/ảnh.
- Bài id 41 (`The Vantage Signal`, 413 TRP) là bài khác, chưa giải; đừng lẫn với bài này.
