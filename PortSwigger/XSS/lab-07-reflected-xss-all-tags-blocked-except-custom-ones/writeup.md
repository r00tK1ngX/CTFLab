# Lab: Reflected XSS into HTML context with all tags blocked except custom ones

## Objective
Khai thác thành công lỗ hổng Reflected XSS trong môi trường có Tường lửa ứng dụng web (WAF) cực kỳ nghiêm ngặt nhằm chặn toàn bộ các thẻ HTML tiêu chuẩn. Vượt qua bộ lọc bằng kỹ thuật sử dụng thẻ tự chế (Custom HTML Tag) `<xss>`, kết hợp bộ thuộc tính nhận tiêu điểm tự động (`id=x`, `tabindex=1`, `onfocus`) và điều hướng mỏ neo `#x` thông qua máy chủ Exploit Server để kích hoạt hộp thoại `alert(document.cookie)`.

---

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Practitioner (Chuyên sâu thực chiến)
- **Điểm tiếp nhận dữ liệu (Entry Point)**: Tham số `search` trong HTTP GET Request (`/?search=...`).
- **Cơ chế phòng thủ của ứng dụng (WAF Defense)**:
  - Danh sách đen (Blacklist) chặn sạch 100% các thẻ HTML chuẩn (`<script>`, `<img>`, `<iframe>`, `<body>`, `<svg>`, `<input>`, `<details>`...) với mã phản hồi: `400 "Tag is not allowed"`.
  - Ngoại lệ: WAF không thể dự đoán được các thẻ do người dùng tự nghĩ ra (Custom Tags) theo chuẩn HTML5, cho phép thẻ `<xss>` trả về mã `200 OK`.
- **Yêu cầu giải quyết bài lab**:
  - Kích hoạt thành công hàm `alert(document.cookie)` hoàn toàn tự động khi nạn nhân truy cập.

---

## Approach & Deep Dive (Giải phẫu toàn diện quá trình tác chiến)

Quá trình điều tra, khắc phục lỗi và hoàn thiện chuỗi khai thác được triển khai qua 5 giai đoạn chi tiết:

### Giai đoạn 1: Thăm dò Tường lửa & Fuzzing tìm thẻ sống sót bằng Burp Intruder
1. Thử nghiệm gửi các thẻ thông thường: `<script>`, `<img>`, `<body>` đều bị WAF chặn đứng với mã `400 Bad Request`.
2. Sử dụng **Burp Intruder** nạp toàn bộ danh sách thẻ HTML từ PortSwigger XSS Cheat Sheet:
   ```http
   GET /?search=<§§> HTTP/2
   ```
3. Kết quả phân tích trạng thái phản hồi:
   - Các thẻ tiêu chuẩn đều bị trả về `400 "Tag is not allowed"`.
   - Bốn thẻ trả về mã `200 OK`: `animate`, `animatemotion`, `animatetransform`, và **`xss`**.
   - Ba thẻ đồ họa `animate*` không thể tự chạy nếu thiếu thẻ mẹ `<svg>` (vốn đã bị chặn). Do đó, **thẻ tự chế `<xss>` là cánh cửa duy nhất để xuyên thủng WAF**!

---

### Giai đoạn 2: Giải phẫu chi tiết cấu trúc thẻ tự chế `<xss id=x onfocus=alert(document.cookie) tabindex=1>#x`

Thẻ tự chế `<xss>` là một thẻ hoàn toàn mới, nó không có sự kiện tự chạy như `onload` hay `onerror`. Để biến nó thành một ngòi nổ tự động mà **nạn nhân không cần click chuột**, ta phải kết hợp chính xác bộ 5 thành phần:

```text
  <xss        id=x          onfocus=alert(...)        tabindex=1       >       #x
    │          │                    │                     │            │        │
    │          │                    │                     │            │        └─ Đứng trên URL: Kính ngắm GPS
    │          │                    │                     │            └────────── Dấu đóng thẻ HTML
    │          │                    │                     └─────────────────────── Tấm vé cấp quyền nhận Focus
    │          │                    └───────────────────────────────────────────── Khối chất nổ (Mã JavaScript)
    │          └────────────────────────────────────────────────────────────────── Biển số nhà định danh
    └───────────────────────────────────────────────────────────────────────────── Tấm áo tàng hình qua WAF
```

1. **`<xss` (Tấm áo tàng hình qua WAF)**:
   - WAF chỉ lập danh sách đen các thẻ có trong đặc tả HTML chuẩn.
   - Thẻ `<xss>` là thẻ tự chế (Custom Element). WAF không nhận diện được chữ `xss` là nguy hiểm nên bỏ qua (`200 OK`).
2. **`id=x` (Biển số định danh)**:
   - Đặt một định danh duy nhất cho thẻ này trong cây DOM để trình duyệt có thể tìm thấy.
3. **`tabindex=1` (Tấm vé cấp quyền nhận Focus)**:
   - Mặc định theo chuẩn HTML, một thẻ lạ như `<xss>` bị coi là "vô tri", không bao giờ nhận được tiêu điểm (Focus).
   - Thuộc tính `tabindex=1` cấp quyền cho thẻ `<xss>` trở thành một phần tử tương tác, cho phép trình duyệt có thể điều hướng tiêu điểm (Focus) vào nó.
4. **`onfocus=alert(document.cookie)` (Bộ lắng nghe sự kiện)**:
   - Đăng ký hàm thực thi: Ngay khi con trỏ tiêu điểm nhảy vào thẻ này, lập tức gọi hàm `alert()` để hiển thị Cookie.
5. **Dấu thăng `#x` ở đuôi URL (Ngòi nổ tự động của Trình duyệt)**:
   - Dấu `#x` đứng trên thanh địa chỉ URL (URL Fragment / Hash).
   - Theo chuẩn điều hướng mỏ neo, khi trình duyệt mở một trang web có `#x`, nó sẽ **tự động cuộn trang và TỰ ĐỘNG CHUYỂN TIÊU ĐIỂM (Focus) thẳng vào phần tử có `id="x"`**!
   - Sự kết hợp giữa `#x` và `tabindex=1` ép sự kiện `onfocus` phải nổ ngay lập tức khi vừa tải trang mà **nạn nhân không cần chạm chuột vào thẻ**!

#### 🔬 Tại sao dấu `#` tuyệt đối KHÔNG ĐƯỢC mã hóa thành `%23`?
- **Quy chuẩn RFC 3986**: URL được chia làm 2 phần:
  - Phần trước dấu `#`: Dữ liệu gửi qua mạng lên máy chủ (Server-side).
  - Phần sau dấu `#` (`#x`): **Mệnh lệnh chỉ đường dành riêng cho Trình duyệt Client-side**, máy chủ không bao giờ nhận được đoạn này.
- **Nếu mã hóa `#` thành `%23`**: Trình duyệt sẽ tưởng `%23` chỉ là văn bản bình thường trong tham số tìm kiếm và gửi lên máy chủ $\rightarrow$ Thanh địa chỉ mất dấu neo `#x` $\rightarrow$ Trình duyệt không tự động Focus $\rightarrow$ **Cuộc tấn công thất bại hoàn toàn!**
- **Do đó, dấu `#` bắt buộc phải để nguyên bản!**

---

### Giai đoạn 3: So sánh Kiến trúc Staging Server: Vì sao dùng `<script>location` mà KHÔNG THỂ dùng `<iframe>`?

Ở bài Lab 06 trước, ta dùng `<iframe>`. Nhưng sang bài Lab 07 này, nếu tiếp tục dùng `<iframe>` thì sẽ thất bại vì **2 bức tường bảo mật cốt tử của trình duyệt**:

| Tiêu chí | Lab 06 (Dùng `<iframe>`) | Lab 07 (Bắt buộc dùng `<script>location`) |
| :--- | :--- | :--- |
| **Mục tiêu hàm thực thi** | Hàm `print()` | Hàm `alert(document.cookie)` |
| **Chính sách Chrome 92+** | Không chặn `print()` trong iframe | **Chặn triệt để `alert()` trong cross-origin iframe!** Nếu dùng `<iframe>`, Chrome âm thầm dập tắt lệnh alert! |
| **Cơ chế kích hoạt ngòi nổ** | Kéo co dãn kích thước khung (`width='100px'`) | Tự động nhảy tiêu điểm qua dấu thăng (`#x`) |
| **Chính sách Focus của Trình duyệt** | Không cần focus | **Cấm cướp tiêu điểm (Focus Delegation Restriction)**: Trình duyệt không bao giờ tự tiện trao Focus vào trong một `<iframe>` khác nguồn nếu không có tương tác người dùng! |

```diff
+ KẾT LUẬN KIẾN TRÚC:
- Dùng <iframe>: Bị nhốt trong khung nhúng khác nguồn -> Dính án cấm alert() của Chrome 92+ và bị liệt tính năng Focus của dấu #x!
+ Dùng <script>location = '...#x';</script>:
  Lệnh chuyển hướng này ĐƯA NẠN NHÂN RA THẲNG CỬA SỔ CHÍNH (Top-Level Window)!
  Khi đã ở cửa sổ chính:
  1. Hàm alert(document.cookie) được thực thi hợp lệ 100%, không bị Chrome chặn!
  2. Dấu thăng #x nằm trên URL chính kích hoạt tính năng tự động Focus vào id=x hoàn hảo!
```

---

### Giai đoạn 4: Các lỗi kỹ thuật kinh điển thường gặp và cách khắc phục

Trong quá trình thực hành trên Exploit Server, có 3 lỗi chết người làm mã độc bị vô hiệu hóa:
1. **Lỗi ngắt dòng chuỗi JavaScript (Multi-line String SyntaxError)**:
   - Viết chuỗi `location = "..."` mà bấm phím Enter xuống dòng giữa chừng sẽ làm JavaScript ném lỗi `Uncaught SyntaxError` và toàn bộ script bị tê liệt. Bắt buộc phải viết liền mạch trên 1 dòng.
2. **Quên khai báo tên sự kiện `onfocus=`**:
   - Nếu chỉ viết `+alert(document.cookie)`, trình duyệt chỉ coi `alert` là một thuộc tính vô nghĩa, không đăng ký sự kiện lắng nghe. Bắt buộc phải có `onfocus=alert(...)`.
3. **Quên ngòi nổ `#x` ở cuối URL**:
   - Thiếu `#x` đồng nghĩa với việc không có tác nhân nào kích hoạt chuyển tiêu điểm tự động vào thẻ.

---

## Step-by-Step Solution

1. Truy cập vào trang web bài lab và bấm nút **Go to exploit server** trên thanh điều hướng.
2. Tại ô **Body** của Exploit Server, dán đoạn mã chuyển hướng chuẩn xác (viết liền trên 1 dòng):
   ```html
   <script>location="https://0ab400300453e59680c1448100540087.web-security-academy.net/?search<xss+id%3Dx+onfocus%3Dalert%28document.cookie%29+tabindex%3D1>#x";</script>
   ```
   *(Thay mã domain bài lab tương ứng của bạn vào phần URL).*
3. Bấm nút **Store** để lưu trữ trang bẫy lên máy chủ của kẻ tấn công.
4. Bấm nút **View exploit** để kiểm tra thực tế:
   - Trình duyệt ngay lập tức chuyển hướng sang trang bài lab có đuôi `#x`.
   - Hộp thoại popup chứa Cookie `document.cookie` bật lên tự động trên màn hình mà không cần bất kỳ cú click chuột nào!
5. Bấm nút **Deliver exploit to victim** để gửi bẫy này cho bot mô phỏng của PortSwigger.
6. Quay lại tab bài lab gốc, thông báo hoàn thành xuất hiện:
   **"Congratulations, you solved the lab!"**.

---

## Mô phỏng Kịch bản Tấn công Thực tế ngoài đời (Real-World Attack Scenario)

Nhiều người thắc mắc: *"Tại sao ngoài đời không gửi thẳng link bài lab kèm `#x` cho nạn nhân mà phải qua Exploit Server?"* 

Dưới đây là bức tranh tác chiến thực tế giải thích lý do vì sao Hacker chuyên nghiệp luôn sử dụng **Máy chủ trung gian (Staging / Exploit Server)**:

```mermaid
sequenceDiagram
    autonumber
    actor Victim as Nạn nhân (Nhà đầu tư)
    participant PhishingMail as Email / Tin nhắn lừa đảo
    participant ExploitServer as Máy chủ Hacker (tin-tuc-hot-24h.com)
    participant TargetBank as Sàn giao dịch / Ngân hàng (victim-bank.com)

    Note over Victim,TargetBank: BỐI CẢNH: Nạn nhân đang đăng nhập tài khoản tại victim-bank.com

    Victim->>PhishingMail: 1. Nhận được email: "Xem danh mục cổ phiếu tiềm năng hôm nay!"
    Note over PhishingMail: Đường link trong email là trang SẠCH:<br/>https://tin-tuc-hot-24h.com/tin-chungkhoan
    Victim->>ExploitServer: 2. Nạn nhân yên tâm click vào link sạch của Hacker
    
    Note over ExploitServer: 3. Trang của Hacker chứa mã ngầm: <script>location='victim-bank.com/?search=<xss...#x';</script>
    ExploitServer-->>Victim: 4. Trả về mã chuyển hướng tức thì (0.1 giây)
    
    Victim->>TargetBank: 5. Trình duyệt tự động bị đẩy sang victim-bank.com kèm thẻ <xss> và #x
    TargetBank-->>Victim: 6. Sàn giao dịch in thẻ <xss id=x tabindex=1> vào trang web
    
    Note over Victim: 7. Đuôi #x ép trình duyệt tự động Focus vào id=x!<br/>onfocus kích hoạt -> Cookie phiên đăng nhập bị đánh cắp!
```

### 🎯 3 Lợi ích sống còn của Máy chủ Trung gian trong thực tế:
1. **Vượt qua bộ lọc Anti-Spam / Anti-Phishing**:
   - Nếu gửi đường link ngân hàng chứa chuỗi độc hại dài ngoằng `?search=<xss...cookie...#x`, các bộ lọc an ninh của Gmail, Zalo, Microsoft Defender sẽ lập tức đánh dấu đỏ và chặn link.
   - Khi gửi đường link máy chủ riêng của hacker (`tin-tuc-hot-24h.com`), link hoàn toàn sạch sẽ và dễ dàng lọt qua mọi bộ lọc thư rác.
2. **Gây dựng lòng tin tuyệt đối với nạn nhân**:
   - Nạn nhân thấy một đường link tin tức bình thường sẽ không hề cảnh giác. Họ bấm vào và bị chuyển hướng ngầm mà mắt thường không kịp nhận ra.
3. **Mô hình kiểm thử của PortSwigger**:
   - Con bot mô phỏng nạn nhân của PortSwigger được lập trình sẵn để đóng vai người dùng bị lừa truy cập vào trang Exploit Server của học viên, giúp đánh giá chính xác khả năng triển khai tấn công nhiều tầng (Multi-stage Attack) của một Pentester.

---

## Remediation (Biện pháp phòng thủ đúng đắn)

1. **Từ bỏ cơ chế Danh sách đen (Blacklist Failure)**:
   - Không thể duy trì một danh sách đen đầy đủ vì HTML5 cho phép khai báo các thẻ tự chế vô hạn (Custom Elements).
2. **Mã hóa đầu ra theo ngữ cảnh (Context-Aware Output Encoding)**:
   - Dù là thẻ chuẩn hay thẻ tự chế, nếu máy chủ mã hóa cặp dấu `<` và `>` thành `&lt;` và `&gt;` trước khi in ra thân HTML `<h1>`, thẻ `<xss>` sẽ bị biến thành chữ văn bản đơn thuần và không thể trở thành phần tử DOM thực thi.
3. **Triển khai Chính sách An ninh Nội dung (Content Security Policy - CSP)**:
   - Thiết lập tiêu đề CSP cấm thực thi mã JavaScript nội dòng (Inline Scripts) và chặn các bộ lắng nghe sự kiện (`unsafe-inline`):
     ```http
     Content-Security-Policy: default-src 'self'; script-src 'self';
     ```
   - Khi có CSP, dù phần tử `<xss>` nhận được Focus, trình duyệt cũng sẽ từ chối thực thi hàm `alert()` bên trong thuộc tính `onfocus`.
