# 📝 RECON NOTES: lemon_grove_leak (FORENSICS) — L3m0nCTF 2026

## 0. Nguồn & truy cập
- Challenge id **53**, `The Lemon Grove Leak`, Forensics, dynamic TRP (394 → 391 TRP lúc nộp),
  74 solves khi bắt đầu / 75 khi nộp, by **enolaHolmes**, CH 3 Gadget Galaxy.
- Board: `/board/the_lemon_grove_leak` — **không có file đính kèm** (`files: []`).
- Brief: *"Lemon Grove's dev team has a public GitHub repo for their storefront. They're pretty
  confident there's nothing sensitive in it — after all, they cleaned up their commits before
  making it public."*

## 1. OSINT — tìm repo
Board page không có link repo ⇒ phải đi tìm. Cách nhanh: GitHub search API (không cần auth):
```bash
curl -s 'https://api.github.com/search/repositories?q=lemon+grove+storefront' -H 'Accept: application/vnd.github+json'
# -> lilo-and-stitch-blues/lemon-grove-storefront
```
(`q=lemongrove+storefront` = 0 hit; `q=lemon-grove` = 12 hit nhưng chỉ repo trên khớp brief.)

## 2. Git recon
```bash
git clone https://github.com/lilo-and-stitch-blues/lemon-grove-storefront.git
git log --all --graph --oneline --decorate
```
```
* 6120158 (main, origin/main) Wire up product loading in entrypoint
* 867b908 Document CI in README
* 4cf360b Configure CI and add .gitattributes      <-- bản .gitattributes ĐÃ XOÁ token
| * 24f83cd (origin/feature/ci-and-config) Add .gitattributes for line-ending normalization  <-- CÒN TOKEN
| * 219a33b WIP: add CI workflow
|/
* d6938e4 Add checkout flow
* f9b9a54 Add product listing module
* 583a485 Initial commit: scaffold storefront
```
Điểm mấu chốt: **main đã được làm sạch** (4cf360b thêm lại `.gitattributes` 3 dòng, không còn
comment), nhưng **remote branch `feature/ci-and-config` vẫn còn commit 24f83cd** với nội dung gốc.
`git log --all -p` (chứ không phải `git log -p`) là thứ lộ ra nó.

## 3. Nội dung leak
```diff
+* text=auto eol=lf
+*.png binary
+*.jpg binary
+# staging webhook debug token, remove before merge: TDNtMG57NGMzZjEyYWE2OGRjOGViZDhkMDNjZDg4N2RmM2U4MGV9
```
Base64 decode:
```
TDNtMG57NGMzZjEyYWE2OGRjOGViZDhkMDNjZDg4N2RmM2U4MGV9
-> L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}
```

## 4. Kiểm tra chéo / loại trừ
- `git fsck --lost-found --unreachable` → rỗng: **không** có dangling commit/blob (GitHub đã prune);
  toàn bộ leak nằm ở ref còn sống (`refs/remotes/origin/feature/ci-and-config`).
- `git log --all --pretty=format: --name-only` → chỉ 8 file, **không có `.env`** (dù `.gitignore`
  có dòng `.env` — đây là decoy nhẹ).
- `git grep -l 'L3m0n\|token\|secret'` qua mọi commit → duy nhất `24f83cd:.gitattributes`.
- `main` (6120158) hoàn toàn sạch ⇒ nếu chỉ xem `main`/`HEAD` sẽ không thấy gì.

## 5. Flag & nộp
```
L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}
```
```
POST /api/v1/challenges/attempt {"challenge_id":53,"submission":"L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}"}
-> {"status":"correct","l3mon":{"value":391,"solves":75,...}}   HTTP 200
```

## 6. Bẫy / bài học
- "Cleaned up commits" = rewrite main / force-push, **không** xoá branch ⇒ luôn `git log --all`,
  `git branch -r`, `git for-each-ref` trước khi kết luận.
- Leak nằm trong **comment** của `.gitattributes`, không phải file `.env`/config — đừng chỉ grep
  theo tên file.
- Token bị bọc base64 ⇒ regex tìm secret phải thử decode mọi chuỗi base64-like.
- Repo phải tìm bằng search API; brief cố tình không cho URL.
- `git fsck` rỗng không có nghĩa "không có gì": dữ liệu có thể nằm ở branch chưa merge.
