# Lab: Reflected XSS into a template literal with angle brackets, single, double quotes, backslash and backticks unicode-escaped

## Objective
Khai thác thành công lỗ hổng Cross-Site Scripting dạng phản xạ (Reflected XSS) nằm trong chuỗi mẫu JavaScript (`Template Literal Context`), vượt qua cơ chế phòng thủ siêu nghiêm ngặt (mã hóa HTML entities `< > "`, bọc ký tự thoát `\'` và mã hóa Unicode backtick `` \` ``) bằng kỹ thuật thực thi biểu thức sống `${...}` để gọi hàm `print()`.

## Given Information
- **Nền tảng**: PortSwigger Web Security Academy
- **Chủ đề**: Cross-Site Scripting (XSS) -> Reflected XSS
- **Mức độ**: Practitioner (Chuyên sâu thực chiến)
- **Điểm tiếp nhận dữ liệu (Entry Point / Source)**: Tham số `search` trong HTTP GET Request trên thanh tìm kiếm (`/?search=...`).
- **Cơ chế phòng thủ của ứng dụng (Defense Mechanisms)**:
  - Cặp dấu ngoặc nhọn `< >` và dấu ngoặc kép `"` bị mã hóa HTML entities.
  - Dấu nháy đơn `'` và dấu gạch chéo ngược `\` bị mã hóa / bọc ký tự thoát.
  - Dấu backtick `` ` `` bị mã hóa Unicode (`\u0060`).
  - Toàn bộ các ký tự dùng để thoát chuỗi (`Breakout characters`) đều bị vô hiệu hóa 100%!
- **Lỗ hổng cốt lõi (Vulnerability Flaw)**:
  - Máy chủ in dữ liệu trực tiếp vào một chuỗi mẫu Template Literal:
    ```javascript
    var message = `0 search results for '${YOUR_INPUT}'`;
    ```
  - Lập trình viên bỏ quên không lọc hoặc vô hiệu hóa cú pháp nội suy biểu thức `${...}` của JavaScript ES6.

## Environment
- **URL bài lab**: `https://[lab-id].web-security-academy.net/`
- **Công cụ tác chiến**: Burp Suite Professional (Repeater)
- **Trình duyệt mục tiêu**: Burp's Built-in Chromium Browser
