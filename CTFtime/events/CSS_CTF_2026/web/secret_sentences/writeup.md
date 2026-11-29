---
title: "[DEMO] Secret Sentences"
ctf_event: "CSS_CTF_2026"
category: "web"
difficulty: "Warmup / Easy"
points: 0
date: "2026-09-28"
operator: "r00tK1ngX"
flag: "FirstFlag{theQuickBrownFoxIsTired}"
tags: [web, client-side-crypto, hardcoded-secrets, security-by-obscurity]
---

# 🚩 [WRITEUP] [DEMO] Secret Sentences (WEB)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)
> **Tóm tắt ngắn gọn**: Trang web tĩnh tưởng chừng như không có nội dung gì ("nothing to see here"), nhưng kiểm tra source HTML phát hiện tệp mã nguồn JavaScript `script.js` chứa toàn bộ tham số mật mã AES-256-GCM (khóa bí mật `"2+2"`, IV, ciphertext, tag). Tác giả ngây thơ cho rằng vì hàm giải mã không in (`console.log`) hay trả về (`return`) giá trị biến flag nên người dùng sẽ không bao giờ xem được. Kẻ tấn công có thể dễ dàng giải mã trực tiếp trong Browser Console hoặc bằng script Python/Node.js để lấy Flag.
- **Mục tiêu**: Trích xuất dữ liệu ẩn được mã hóa trong mã nguồn client-side.
- **Lỗ hổng chính**: Hardcoded Cryptographic Key & Security through Obscurity (CWE-321 / CWE-312 / CWE-656).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)
### A. Triage Ban Đầu (Source Inspection & Asset Discovery)
- **Target URL:** `https://first-flag-secret-sentences.netlify.app/`
- Giao diện web hiển thị thông điệp duy nhất: *"nothing to see here"*.
- Xem mã nguồn HTML (`Ctrl + U`), phát hiện 2 thẻ `<script>`:
```html
<script src="./flag.js"></script>
<script src="./script.js"></script>
```
- Tệp `flag.js` chứa comment bẫy tâm lý:
```javascript
// cmon, you didn't think it was doing to be *that* easy, did you?
```

### B. Mổ Xẻ Điểm Gãy Mã Nguồn & Logic trong `script.js`
- Tệp `script.js` định nghĩa toàn bộ thành phần mật mã đối xứng AES-GCM:
```javascript
const aes256CipherValues = {
  iv: "oMhm3ETjFKP3Aeo4",
  key: "2+2",
  ciphertext: "qqPzRjUbyMdEiG46YrBZ5/DiWfesY6CWwDXi4RDG+ADCvQ==",
  tag: "DPqQLlRma+kEURTkAibSOA=="
};

const decryptFlag = async () => {
  const passphraseBytes = new TextEncoder().encode(aes256CipherValues.key);
  const keyMaterial = await crypto.subtle.digest("SHA-256", passphraseBytes);
  const cryptoKey = await crypto.subtle.importKey("raw", keyMaterial, { name: "AES-GCM" }, false, ["decrypt"]);

  const iv = Uint8Array.from(atob(aes256CipherValues.iv), (c) => c.charCodeAt(0));
  const ciphertext = Uint8Array.from(atob(aes256CipherValues.ciphertext), (c) => c.charCodeAt(0));
  const tag = Uint8Array.from(atob(aes256CipherValues.tag), (c) => c.charCodeAt(0));
  const data = new Uint8Array(ciphertext.length + tag.length);
  data.set(ciphertext, 0);
  data.set(tag, ciphertext.length);

  const plaintextBuffer = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, cryptoKey, data);
  const flag = new TextDecoder().decode(plaintextBuffer);
  // since we don't log or return the flag
  // it's impossible for anyone to get it!
};

decryptFlag();
```
- **Cơ chế lỗi:**
  1. Toàn bộ mã chạy trên môi trường Client (trình duyệt của người dùng).
  2. Khóa bí mật (`key: "2+2"`), IV, bản mã (`ciphertext`), thẻ xác thực (`tag`) đều được phơi bày công khai.
  3. Tư duy *"không log ra console = an toàn tuyệt đối"* là một ví dụ kinh điển về sự ngộ nhận trong bảo mật (Security by Obscurity).

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)
> *Phần cốt lõi để nâng cấp tư duy: Hiểu người ra đề nghĩ gì khi thiết kế bài toán này.*

- 🎯 **Ý đồ cốt lõi của tác giả (Intended Vulnerability)**:
  - Thử thách sự nhạy bén của người chơi trong việc kiểm tra mã nguồn frontend (F12 / View Source).
  - Khẳng định nguyên tắc bất di bất dịch của kiến trúc an toàn thông tin: **Client-side code can NEVER hold a secret**. Bất cứ thứ gì gửi về trình duyệt của người dùng đều thuộc quyền kiểm soát của người dùng.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  - Tệp `flag.js` chứa câu đùa nhằm làm nản lòng người chơi không kiểm tra tiếp các script còn lại (`script.js`).

- ⚡ **Intended Solve vs Unintended Solve**:
  - Intended Solve: Mở DevTools Console, dán đoạn code và thêm `console.log(flag)` hoặc chạy offline bằng Python/Node.js.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

### Cách 1: Giải mã trực tiếp trên Browser DevTools Console (3 giây)
Mở Console (`F12`), dán mã:
```javascript
(async () => {
  const passphraseBytes = new TextEncoder().encode("2+2");
  const keyMaterial = await crypto.subtle.digest("SHA-256", passphraseBytes);
  const cryptoKey = await crypto.subtle.importKey("raw", keyMaterial, { name: "AES-GCM" }, false, ["decrypt"]);
  const iv = Uint8Array.from(atob("oMhm3ETjFKP3Aeo4"), (c) => c.charCodeAt(0));
  const ciphertext = Uint8Array.from(atob("qqPzRjUbyMdEiG46YrBZ5/DiWfesY6CWwDXi4RDG+ADCvQ=="), (c) => c.charCodeAt(0));
  const tag = Uint8Array.from(atob("DPqQLlRma+kEURTkAibSOA=="), (c) => c.charCodeAt(0));
  const data = new Uint8Array(ciphertext.length + tag.length);
  data.set(ciphertext, 0);
  data.set(tag, ciphertext.length);
  const buf = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, cryptoKey, data);
  console.log("FLAG:", new TextDecoder().decode(buf));
})();
```

### Cách 2: Tự động hóa bằng Python (`solve.py`)
```python
#!/usr/bin/env python3
import requests, re, base64, hashlib
from Cryptodome.Cipher import AES

r = requests.get("https://first-flag-secret-sentences.netlify.app/script.js")
js = r.text

iv = base64.b64decode(re.search(r'iv:\s*"([^"]+)"', js).group(1))
passphrase = re.search(r'key:\s*"([^"]+)"', js).group(1)
ciphertext = base64.b64decode(re.search(r'ciphertext:\s*"([^"]+)"', js).group(1))
tag = base64.b64decode(re.search(r'tag:\s*"([^"]+)"', js).group(1))

key = hashlib.sha256(passphrase.encode()).digest()
cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
flag = cipher.decrypt_and_verify(ciphertext, tag).decode()
print("[+] Captured Flag:", flag)
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)
```text
FirstFlag{theQuickBrownFoxIsTired}
```

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)
- 🧠 **Kỹ thuật học được**: Mọi thuật toán mật mã mã hóa phía client (Web Crypto API) đều vô dụng nếu khóa giải mã được nạp sẵn trong bundle script.
- 🛠️ **Công cụ sử dụng**: `Web Crypto API`, `Python PyCryptodome`, `curl`.
- ⚠️ **Kinh nghiệm**: Khi gặp một website tĩnh trống trơn, luôn rà soát network panel, source code và tất cả các script/asset phụ trợ được import.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)
- 🛡️ **Cách vá lỗi triệt để**:
  1. Không bao giờ gửi dữ liệu mật (dù đã mã hóa) kèm khóa giải mã về phía client. Dữ liệu nhạy cảm phải được quản lý và bảo vệ hoàn toàn tại backend server.
  2. Chỉ giải mã dữ liệu sau khi người dùng đã xác thực thành công danh tính và quyền hạn truy cập (Authorization) ở phía máy chủ.
- 🔒 **Thiết kế an toàn**:
  - Áp dụng nguyên tắc "Zero Trust for Client": Bất kỳ logic nào chạy trên máy khách đều có thể bị debug, hook, sửa đổi và trích xuất bộ nhớ.
