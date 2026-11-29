# Lab: Reflected XSS into attribute with angle brackets HTML-encoded

## Objective
Khai thác thành công lỗ hổng Reflected XSS bằng cách phá vỡ ranh giới của thuộc tính HTML (`Attribute Context`), vượt qua cơ chế phòng thủ mã hóa dấu ngoặc nhọn `< >` để thực thi câu lệnh JavaScript `alert(1)`.

---

## Approach

Quá trình điều tra và khai thác tuân thủ quy trình 4 giai đoạn chuẩn của một Web Pentester:

### Bước 1: Thăm dò bề mặt & Nhận diện điểm phản xạ kép (Double Reflection Recon)
- Gửi một chuỗi Canary duy nhất `anhdung` vào ô tìm kiếm:
  `GET /?search=anhdung HTTP/1.1`
- Sử dụng công cụ DevTools (`F12`), quét tìm chuỗi `anhdung` trong mã nguồn phản hồi và phát hiện dữ liệu xuất hiện tại **2 vị trí khác nhau**:
  - **Vị trí 1 (Tiêu đề)**: Nằm giữa thẻ `<h1>`:
    ```html
    <h1>0 search results for 'anhdung'</h1>
    ```
  - **Vị trí 2 (Ô tìm kiếm)**: Nằm bên trong thuộc tính `value` của thẻ `<input>`:
    ```html
    <input type="text" placeholder="Search the blog..." name="search" value="anhdung">
    ```

### Bước 2: Kiểm tra bộ lọc phòng thủ (Defense Probing)
- Thử nghiệm gửi chuỗi ký tự điều khiển: `anhdung<>"'`
- Kiểm tra lại 2 vị trí phản hồi trên DevTools:
  - **Tại thẻ `<h1>`**: Dữ liệu bị biến đổi thành `anhdung&lt;&gt;&quot;&#x27;`. Ký tự `<` và `>` đã bị mã hóa thành thực thể an toàn. Do đó, điểm phản xạ 1 bị vô hiệu hóa, không thể chèn thẻ `<script>` hay `<img>`.
  - **Tại thẻ `<input>`**: Cặp dấu `< >` bị mã hóa, nhưng **dấu ngoặc kép `"` được máy chủ in ra nguyên vẹn 100%**:
    ```html
    <input ... value="anhdung&lt;&gt;"'">
    ```
- **Xác định lỗ hổng phòng thủ (Defensive Flaw)**:
  - Lập trình viên mắc sai lầm kinh điển: Chỉ tập trung chặn `<` và `>` vì ngộ nhận rằng XSS bắt buộc phải mở thẻ HTML mới.
  - Lập trình viên bỏ quên không mã hóa dấu ngoặc kép `"` trong thuộc tính thẻ.

### Bước 3: Phân tích Ngữ cảnh & Lựa chọn chiến thuật (Attribute Context Strategy)
- Dữ liệu của ta đang bị giam giữ bởi cặp dấu ngoặc kép `value="..."`.
- Vì không thể dùng `<` và `>` để đóng thẻ `<input>` và mở thẻ mới, ta áp dụng kỹ thuật: **Ở lại bên trong thẻ `<input>` và cài cắm thuộc tính sự kiện mới (Event Handler Injection)**.
- Mục tiêu:
  1. Dùng dấu `"` đầu tiên để đóng thuộc tính `value=""`.
  2. Thêm sự kiện kích hoạt mã độc: `onfocus="alert(1)"`.
  3. Thêm thuộc tính tự động điều khiển: `autofocus` (để mã tự động nổ ngay khi mở trang mà không cần nạn nhân bấm chuột).
  4. Hóa giải dấu `"` còn sót lại ở đuôi bằng `="` (hoặc `x="`).

---

## Step-by-Step Solution

1. Truy cập vào trang web của bài lab.
2. Tại thanh tìm kiếm (hoặc trực tiếp trên thanh URL), nhập payload khai thác:
   ```text
   " onfocus="alert(1)" autofocus="
   ```
3. Bấm **Search** (hoặc nhấn phím `Enter`).
4. Bức thư HTTP Request gửi đi:
   ```http
   GET /?search=%22+onfocus%3D%22alert(1)%22+autofocus%3D%22 HTTP/1.1
   Host: [lab-id].web-security-academy.net
   User-Agent: Mozilla/5.0 ...
   ```
5. Phản hồi từ máy chủ (HTTP Response) in payload vào thẻ `<input>`:
   ```html
   <input type="text" placeholder="Search the blog..." name="search" value="" onfocus="alert(1)" autofocus="">
   ```
6. Trình duyệt tải trang web, gặp thuộc tính `autofocus` liền tự động trỏ chuột vào ô nhập liệu $\rightarrow$ Sự kiện `onfocus` lập tức được kích hoạt $\rightarrow$ Hộp thoại `alert(1)` bật lên.
7. Bài lab được giải quyết thành công (**Solved**).

---

## Why It Works (Mổ xẻ chuyên sâu cơ chế kỹ thuật)

### 1. Cơ chế phân tích cú pháp thuộc tính thẻ của trình duyệt (Attribute Parsing Mechanics)
Trình duyệt phân tích một thẻ HTML mở `<input ...>` theo danh sách các cặp `tên_thuộc_tính="giá_trị"`:
```text
<input ... value="" onfocus="alert(1)" autofocus="">
│                 │  │                 │
│                 │  │                 └─ Thuộc tính 3: autofocus (tự động focus)
│                 │  └─────────────────── Thuộc tính 2: onfocus (bộ lắng nghe sự kiện)
│                 └────────────────────── Thuộc tính 1: value (giá trị rỗng)
└──────────────────────────────────────── Thẻ mở input
```
- **Ký tự `"` đầu tiên**: Báo hiệu cho trình duyệt rằng giá trị của thuộc tính `value` đã kết thúc. Giá trị lúc này là rỗng `""`.
- **Khoảng trắng tiếp theo**: Phân tách sang một thuộc tính mới hoàn toàn hợp lệ.
- **`onfocus="alert(1)"`**: Trình duyệt đăng ký một hàm callback lắng nghe sự kiện: *"Hễ khi nào phần tử này nhận được tiêu điểm (focus) từ chuột hoặc bàn phím, hãy thực thi đoạn mã JavaScript `alert(1)`"*.
- **`autofocus`**: Thuộc tính chuẩn của HTML5. Ngay khi sự kiện `DOMContentLoaded` hoàn tất, trình duyệt bắt buộc phải tự động di chuyển con trỏ chuột vào ô input này.
- **Chuỗi kích hoạt tự động**: `autofocus` kích hoạt $\rightarrow$ ô input được focus $\rightarrow$ sự kiện `onfocus` nổ $\rightarrow$ `alert(1)` được thực thi ngay lập tức. Nạn nhân không cần bấm bất kỳ phím nào!
- **Ký tự `="` ở cuối**: Bắt cặp với dấu ngoặc kép có sẵn ở đuôi mã nguồn (`...value="[PAYLOAD]">`) tạo thành `autofocus=""`, giúp cú pháp HTML hoàn toàn sạch đẹp và không phát sinh lỗi phân tích cú pháp.

### 2. Sự thất bại của cơ chế phòng thủ chọn lọc (Selective Encoding Failure)
- Lỗ hổng này chứng minh một định lý an ninh mạng quan trọng: **Chặn ký tự `< >` chỉ có tác dụng bảo vệ HTML Body Context, hoàn toàn vô dụng trong Attribute Context!**
- Một khi kẻ tấn công đã nằm bên trong một thẻ HTML sẵn có, họ không cần tạo thẻ mới mà có thể biến chính thẻ đó thành vũ khí bằng các thuộc tính sự kiện của trình duyệt.

---

## Alternative Payloads (Các phương án thay thế)

Nếu thuộc tính `autofocus` bị bộ lọc chặn lại, ta có thể dùng các thuộc tính sự kiện dựa trên hành vi của người dùng:

1. **Sự kiện rê chuột (`onmouseover`)**:
   ```text
   " onmouseover="alert(1)" x="
   ```
   - *Cơ chế*: Khi người dùng vô tình di chuyển con trỏ chuột lướt ngang qua ô tìm kiếm, hộp thoại `alert(1)` sẽ xuất hiện.
2. **Sự kiện click chuột (`onclick`)**:
   ```text
   " onclick="alert(1)" x="
   ```
   - *Cơ chế*: Khi người dùng bấm chuột vào ô tìm kiếm để gõ chữ, mã độc sẽ kích hoạt.

---

## Final Result
- Hộp thoại `alert(1)` bật lên tự động ngay khi vừa tải trang.
- URL khai thác trên thanh địa chỉ:
  ```text
  https://[lab-id].web-security-academy.net/?search=%22+onfocus%3D%22alert(1)%22+autofocus%3D%22
  ```
- Banner hoàn thành bài lab xuất hiện: **"Congratulations, you solved the lab!"**.

---

## What I Learned (Kinh nghiệm đúc kết & Bài học phòng thủ)

1. **Nhận diện điểm phản xạ (Reflection Point Mapping)**: Khi một dữ liệu xuất hiện ở nhiều nơi trên trang web (như `<h1>` và `<input>`), phải kiểm tra bộ lọc tại từng vị trí một. Một vị trí bị chặn không có nghĩa là vị trí kia cũng an toàn!
2. **Quy tắc vàng của Attribute Context**:
   - Nếu dữ liệu nằm trong `value="..."`, chìa khóa để thoát ra luôn là **dấu ngoặc kép `"`**.
   - Nếu dữ liệu nằm trong `value='...'`, chìa khóa để thoát ra luôn là **dấu nháy đơn `'`**.
3. **Cặp bài trùng `onfocus` + `autofocus`**: Đây là vũ khí mạnh nhất trong Attribute Context vì nó biến một cuộc tấn công đòi hỏi tương tác (User Interaction) thành cuộc tấn công **hoàn toàn tự động (Zero Interaction)**.
4. **Biện pháp khắc phục chuẩn mực cho Lập trình viên (Remediation)**:
   - Khi in dữ liệu người dùng vào thuộc tính của thẻ HTML, **bắt buộc phải mã hóa cả dấu ngoặc kép và dấu nháy đơn**:
     - `"` chuyển thành `&quot;`
     - `'` chuyển thành `&#x27;`
   - Khi đó, nếu kẻ tấn công nhập `" onfocus=...`, mã nguồn trả về sẽ là:
     ```html
     <input type="text" name="search" value="&quot; onfocus=&quot;alert(1)&quot; autofocus=&quot;">
     ```
     Trình duyệt hiểu toàn bộ đoạn đó chỉ là giá trị hiển thị bên trong ô input, không bao giờ tách ra thành thuộc tính sự kiện mới!
