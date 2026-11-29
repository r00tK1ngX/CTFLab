# Bandit Level 32 → Level 33

## Credentials
- Host: `bandit.labs.overthewire.org`
- Port: `2220`
- User: `bandit32`
- Password: `pWuj5jBQ6IgV0NXwiH6g1pXRF8S1YvbT`

## Objective
Sau chuỗi bài về Git, thử thách đưa ta trở lại với một kỹ thuật kinh điển trong bảo mật Linux: **Vượt ngục vỏ bọc dòng lệnh bị giới hạn (Restricted Shell Escape / Uppercase Shell Jail)**. Người chơi cần đăng nhập vào máy chủ bằng tài khoản `bandit32`. Tại đây, bạn sẽ bị nhốt trong một shell đặc biệt tự động chuyển toàn bộ lệnh gõ thành chữ in hoa. Nhiệm vụ của ta là tìm cách thoát khỏi shell này để mở ra một shell tiêu chuẩn (`/bin/sh`), từ đó đọc mật khẩu của `bandit33` tại `/etc/bandit_pass/bandit33`.

## Given Information
- Lời dẫn: *"After all this git stuff, it’s time for another escape. Good luck!"*
- Lệnh gợi ý: `sh`, `man`.
- Mật khẩu đăng nhập: `pWuj5jBQ6IgV0NXwiH6g1pXRF8S1YvbT`.

## Environment
Máy chủ từ xa `bandit.labs.overthewire.org` thông qua SSH trên cổng `2220`.
