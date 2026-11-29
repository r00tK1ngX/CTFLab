# 📝 RECON NOTES: ticketvault (WEB)

- **Target URL / Host:** http://144.217.91.111:3001 (challenge instance của Africa battleCTF 2026 Qualifier)
- **Port / Service:** 3001/tcp — Node.js + Express 4.18.2 + express-session 1.17.3 + MongoDB driver 5.7.0, EJS view engine (header `X-Powered-By: Express`), nginx/1.27.5 ở trước
- **Credentials / Leaks:** không cần — tự đăng ký (`POST /register` set `req.session.username` luôn, không cần verify)
- **Initial Clues:**
  - Source đính kèm: `server.js` (103 dòng) + `package.json`
  - Endpoint đáng ngờ: `GET /tickets/search` → `buildScopedFilter(req)` rồi `db.collection('tickets').find(filter)`
  - Form search có mục `Advanced filter (JSON, power users)` → tham số `filter` là JSON do client cung cấp
- **Điểm gãy:** `buildScopedFilter()` trộn document JSON của người dùng **vào** filter phân quyền `{owner: <me>}`
  → toán tử MongoDB (`$or`, `$ne`, `$regex`) sống sót → đọc chéo tenant (BOLA / NoSQL operator injection)
- **Bằng chứng chạy thật:** `solve.py` (trong thư mục này) → payload `{"$or":[{"owner":{"$ne":"<user>"}}]}`
  trả về **toàn bộ** ticket của hệ thống, gồm ticket của `admin`:
  `Root cause analysis - incident 2024-03` → `Access recovery token: CTF{a1428a3ae5db7d74d6c6d1eab1c6296f}`
- **Flag:** `CTF{a1428a3ae5db7d74d6c6d1eab1c6296f}` (lưu ở `flag.txt`) — đã submit & được chấp nhận (`solved_by_me: true`)
- **Ghi chú phụ:** thử lấy thêm `db.js` / `utils/ticketFilter.js` / `views/*.ejs` từ `/files/<uuid>/<tên>?token=...`
  → **404**: mỗi file upload có uuid riêng, không thể path-swap. Phân tích black-box + `server.js` là đủ.
