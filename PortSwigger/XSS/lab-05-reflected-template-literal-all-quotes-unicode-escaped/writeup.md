# Lab: Reflected XSS into a template literal with angle brackets, single, double quotes, backslash and backticks unicode-escaped

## Objective
Khai thác thành công lỗ hổng Reflected XSS trong ngữ cảnh chuỗi mẫu JavaScript ES6 (`Template Literal`) bằng kỹ thuật nội suy biểu thức sống `${...}`, không cần thoát khỏi chuỗi (Zero-Breakout Attack) để thực thi hàm `print()`.

---

## Approach

### Bước 1: Thăm dò phản xạ bằng Burp Repeater (Canary Probing)
- Gửi yêu cầu tìm kiếm với từ khóa nhận diện `anhdung` qua Burp Suite:
  ```http
  GET /?search=anhdung HTTP/2
  Host: [lab-id].web-security-academy.net
  ```
- Quan sát điểm phản xạ trong khung Response của Burp Repeater:
  ```javascript
  <script>
      var message = `0 search results for 'anhdung'`;
      document.getElementById('searchMessage').innerText = message;
  </script>
  ```
- **Xác định Ngữ cảnh**:
  - Dữ liệu không nằm trong cặp dấu `'...'` hay `"..."`.
  - Dữ liệu nằm lọt thỏm trong cặp dấu backtick `` `...` ``. Đây chính là **Template Literal** (Chuỗi mẫu ES6).

### Bước 2: Kiểm tra cơ chế phòng thủ (Defense Analysis)
- Thử nghiệm gửi toàn bộ các ký tự thoát chuỗi: `< > ' " \ \``
- Kết quả kiểm tra trong mã phản hồi:
  - `< >` bị mã hóa thành `&lt; &gt;`.
  - `"` bị mã hóa thành `&quot;`.
  - `'` bị mã hóa hoặc escape.
  - `` ` `` bị mã hóa Unicode thành `\u0060`.
  - Dấu `\` cũng bị bọc thoát.
- **Kết luận**: Mọi nỗ lực bẻ khóa chuỗi theo phương pháp truyền thống (String Breakout) đều bị bóp nghẹt hoàn toàn!

### Bước 3: Đòn tấn công không cần thoát chuỗi (Zero-Breakout Execution)
- Trong JavaScript ES6, chuỗi mẫu cho phép đặt biểu thức vào giữa cú pháp `${...}` (Expression Interpolation).
- Trình thông dịch JavaScript Engine trước khi ghép chuỗi **buộc phải thực thi và tính toán giá trị của biểu thức nằm bên trong `${...}`**.
- Nếu đưa một hàm thực thi vào `${...}`:
  - `${alert(1)}` hoặc `${print()}`
  - Trình duyệt sẽ buộc phải chạy hàm đó ngay lập tức!

---

## Step-by-Step Solution

1. Bắt gói tin tìm kiếm trên Burp Suite và gửi sang tab **Repeater** (`Ctrl + R`).
2. Sửa đường dẫn yêu cầu tại dòng 1:
   ```http
   GET /?search=anhdung${print()} HTTP/2
   ```
3. Bấm **Send** (`Ctrl + Space`).
4. Quan sát mã nguồn trả về ở khung Response:
   ```javascript
   var message = `0 search results for 'anhdung${print()}'`;
   ```
5. Chuyển sang tab **Render** của Burp Repeater (hoặc mở trên Burp Browser):
   - Hộp thoại in ấn `print()` được kích hoạt.
   - Dòng chữ trên giao diện hiển thị: `0 search results for 'anhdungundefined'`.
   - Banner màu đỏ cam xuất hiện: **"Congratulations, you solved the lab!"**.

---

## Deep Dive: Giải mã hai hiện tượng kỹ thuật đặc biệt

### 1. Tại sao `${print()}` hoặc `${alert(1)}` lại chạy được hàm thay vì chỉ nhét biến?
- **Khái niệm "Biểu thức" (Expression) vs "Biến" (Variable)**:
  - Cú pháp `${...}` trong JS (tương tự `{...}` trong f-string của Python) nhận vào một **biểu thức tính toán**.
  - Lời gọi hàm `print()` là một biểu thức. Để biết được giá trị chuỗi cần ghép vào là gì, JavaScript Engine bắt buộc phải **gọi và thực thi hàm đó trước**!
- **Tại sao lại xuất hiện chữ `undefined` trong `anhdungundefined`?**:
  - Hàm `print()` sau khi mở cửa sổ in ấn thì không trả về dữ liệu gì $\rightarrow$ Giá trị trả về là `undefined`.
  - JS Engine lấy giá trị `undefined` đó nối vào chuỗi: `'anhdung' + undefined` $\rightarrow$ sinh ra chữ `anhdungundefined`!
  - Đây là bằng chứng không thể chối cãi rằng hàm đã bị ép chạy!

### 2. Tại sao `${alert(1)}` không Solved mà `${print()}` lại Solved ngay?
- **Cơ chế bảo mật Chrome 92+ (Cross-Origin Iframe Alert Blocking)**:
  - Từ phiên bản Chromium 92, trình duyệt chặn triệt để hàm popup `alert()` bên trong các khung nhúng iframe khác nguồn để chống tấn công lừa đảo/spam.
  - Môi trường kiểm thử tự động của PortSwigger chạy qua iframe, do đó lệnh `alert(1)` bị trình duyệt Chromium chặn không cho nổ.
  - Hàm `print()` mở giao diện in ấn hệ thống, không bị hạn chế bởi chính sách chặn popup iframe $\rightarrow$ PortSwigger ghi nhận payload thực thi thành công 100%.

---

## Remediation (Biện pháp phòng thủ)

1. **Tuyệt đối không dùng Template Literal cho dữ liệu người dùng chưa lọc**:
   - Không đưa trực tiếp biến người dùng vào giữa cặp dấu `` `...` ``.
2. **Khử ký tự nội suy**:
   - Nếu bắt buộc phải dùng Template Literal, máy chủ phải mã hóa ký tự `$` thành `\$` hoặc `\u0024` trước khi in dữ liệu vào mã nguồn HTML.
