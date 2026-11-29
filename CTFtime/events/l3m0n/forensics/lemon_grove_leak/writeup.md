---
title: "The Lemon Grove Leak"
ctf_event: "L3m0nCTF 2026"
category: "forensics"
difficulty: "Easy"
points: 391
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}"
tags: [forensics, git-history, osint, secret-leak, base64]
---

# 🚩 [WRITEUP] The Lemon Grove Leak (FORENSICS)

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

> Brief nói dev team "đã dọn commit trước khi public repo". Họ dọn **main** nhưng **quên xoá
> branch `feature/ci-and-config`** — commit `24f83cd` trên branch đó vẫn chứa một dòng comment
> trong `.gitattributes`: *"staging webhook debug token, remove before merge: <base64>"*.
> `git log --all` lôi ra được, base64 decode ⇒ flag.

- **Mục tiêu**: tìm repo GitHub của "Lemon Grove" và khai thác secret còn sót trong git history.
- **Lỗ hổng chính**: secret leak qua **git history / unmerged remote branch** (không phải lỗi code).
- **Kết quả**: `L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}` (391 TRP, server xác nhận `correct`).

---

## 02. TRINH SÁT & MỔ XẺ MÃ NGUỒN (RECON & ROOT CAUSE ANALYSIS)

### A. Triage

Challenge **không có file đính kèm** (`files: []`). Brief chỉ có: *"Lemon Grove's dev team has a
public GitHub repo for their storefront… they cleaned up their commits before making it public."*

⇒ Bài này là **OSINT + git forensics**, không phải phân tích file.

### B. Tìm repo

Board page không có link. Dùng GitHub search API (không cần token):

```bash
curl -s 'https://api.github.com/search/repositories?q=lemon+grove+storefront' \
     -H 'Accept: application/vnd.github+json'
# total_count=1 -> lilo-and-stitch-blues/lemon-grove-storefront
```

### C. Git history — chỗ rò rỉ

```bash
git clone https://github.com/lilo-and-stitch-blues/lemon-grove-storefront.git
git log --all --graph --oneline --decorate
```
```
* 6120158 (main, origin/main) Wire up product loading in entrypoint
* 867b908 Document CI in README
* 4cf360b Configure CI and add .gitattributes          # bản SẠCH (3 dòng)
| * 24f83cd (origin/feature/ci-and-config) Add .gitattributes for line-ending normalization
| * 219a33b WIP: add CI workflow
|/
* d6938e4 Add checkout flow
* f9b9a54 Add product listing module
* 583a485 Initial commit: scaffold storefront
```

`main` đã được "dọn": commit `4cf360b` tạo lại `.gitattributes` sạch. Nhưng commit `24f83cd`
trên **remote branch chưa merge** vẫn còn:

```diff
 * text=auto eol=lf
 *.png binary
 *.jpg binary
+# staging webhook debug token, remove before merge: TDNtMG57NGMzZjEyYWE2OGRjOGViZDhkMDNjZDg4N2RmM2U4MGV9
```

```python
base64.b64decode("TDNtMG57NGMzZjEyYWE2OGRjOGViZDhkMDNjZDg4N2RmM2U4MGV9")
# b'L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}'
```

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (CHALLENGE AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ cốt lõi**:
  - Dạy đúng một kỹ năng forensics: **git history không bị "xoá" bằng cách sửa file ở commit
    mới**. Muốn xoá thật phải rewrite history + xoá mọi ref + expire reflog + force-push.
  - Tác giả cố tình dựng **hai nhánh song song**: `main` sạch (4cf360b) và
    `feature/ci-and-config` bẩn (24f83cd). Người chơi chỉ nhìn `HEAD`/`main` sẽ thấy "không có gì";
    `git log --all` hoặc `git branch -r` mới lộ.
  - Chọn file `.gitattributes` làm nơi giấu: dev hay thêm comment "nhắc nhở" vào file cấu hình
    — đúng thói quen thật, nên bẫy rất tự nhiên.
  - Bọc token base64: vừa "trông như token", vừa buộc người chơi decode thay vì grep chuỗi
    `L3m0n{`.

- 🕳️ **Bẫy tâm lý & Rabbit Holes**:
  1. **`git fsck --lost-found`** rỗng ⇒ nhiều người kết luận "không có object rác". Đúng là
     GitHub đã prune dangling object, nhưng leak nằm ở **ref còn sống** (remote branch) nên fsck
     không bao giờ thấy.
  2. **`.gitignore` có `.env`** ⇒ dễ lao vào đi tìm `.env`/config bị commit nhầm. Không có file nào
     như vậy trong toàn bộ history (chỉ 8 file, xem `git log --all --name-only`).
  3. Chỉ `git log -p` (mặc định chỉ branch hiện tại) ⇒ **không thấy** commit 24f83cd. Phải
     `--all`, hoặc `git log origin/feature/ci-and-config`.
  4. Đi tìm repo theo `lemongrove` (không dấu cách) ⇒ 0 kết quả; phải thử nhiều biến thể
     (`lemon grove`, `lemon-grove`, `storefront`).
  5. Nghĩ token là "webhook secret" thật cần dùng cho API nào đó — thực chất chỉ cần decode.

- ⚡ **Intended vs Unintended**:
  - **Intended**: clone → `git log --all` → thấy token base64 ở `.gitattributes` → decode.
  - **Unintended**: dùng GitHub API để liệt kê tất cả branch (`/branches`, `/commits?sha=<branch>`)
    hoặc `git ls-remote` rồi fetch riêng từng branch — cùng kết quả, không cần clone full.
  - Không có đường tắt kiểu "flag nằm trong README": README sạch hoàn toàn.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT (STEP-BY-STEP EXPLOITATION)

1. **OSINT repo**: `GET https://api.github.com/search/repositories?q=lemon+grove+storefront`
   → `lilo-and-stitch-blues/lemon-grove-storefront`.
2. **Clone full** (`git clone`, không `--depth 1` — shallow sẽ mất history/branch).
3. **Liệt kê mọi ref**: `git for-each-ref`, `git branch -r`
   → `main`, `origin/feature/ci-and-config`.
4. **Quét patch của TẤT CẢ ref**: `git log --all -p` → tìm dòng chứa `token|secret|password|api_key`.
5. **Decode base64** chuỗi `TDNtMG57…` → `L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}`.
6. **Kiểm chứng chéo**:
   - `git fsck --unreachable` rỗng (loại trừ dangling object),
   - `git log --all --name-only` chỉ 8 file, không có `.env`,
   - `git grep -l 'L3m0n\|token\|secret'` qua mọi commit → duy nhất `24f83cd:.gitattributes`.
7. **Nộp**: `POST /api/v1/challenges/attempt` + `CSRF-Token` → `correct`, 391 TRP.

### 💻 PoC hoàn chỉnh

```bash
cd ~/CTFLab/CTFtime/events/l3m0n/forensics/lemon_grove_leak
python3 solve.py
# [*] refs: main / origin/feature/ci-and-config ...
# [*] scanning all refs for secrets ...
#     +# staging webhook debug token, remove before merge: TDNtMG57...
# [+] decoded: L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}
```
`solve.py`: clone nếu thiếu → in refs + graph → `git log --all -p` tìm dòng nghi vấn →
regex base64 → decode → assert `L3m0n{`.

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}
```

Bằng chứng:
```
commit  : 24f83cd (origin/feature/ci-and-config), file .gitattributes
raw     : TDNtMG57NGMzZjEyYWE2OGRjOGViZDhkMDNjZDg4N2RmM2U4MGV9
decoded : L3m0n{4c3f12aa68dc8ebd8d03cd887df3e80e}
submit  -> {"status":"correct","l3mon":{"value":391,"solves":75}}   HTTP 200
```

---

## 06. KIẾN THỨC & BÀI HỌC RÚT RA (KEY TAKEAWAYS & LESSONS LEARNED)

- 🧠 **Kỹ thuật**:
  - Secret trong git: luôn `git log --all -p`, `git branch -a`, `git for-each-ref`,
    `git rev-list --all | xargs git grep`. `git fsck` chỉ tìm object **unreachable**, không thấy
    ref còn sống.
  - "Đã cleanup commit" ≠ "đã xoá secret": phải rewrite + xoá ref + expire reflog.
  - OSINT repo: GitHub search API không cần auth, hỗ trợ `q=` + `per_page`.
  - Token hay bị bọc base64 → sau khi grep theo từ khoá, luôn thử decode các chuỗi base64-like.
- 🛠️ **Công cụ**: `git` (log/for-each-ref/fsck/grep), GitHub REST API, `base64`.
- ⚠️ **Sai lầm & thời gian lãng phí**:
  - Clone `--depth 1` sẽ mất branch/history → không thấy leak.
  - Chỉ chạy `git log -p` (thiếu `--all`).
  - Tin vào `git fsck` rỗng.
  - Đi tìm `.env` chỉ vì `.gitignore` nhắc tới nó (decoy).
  - Search đúng một biến thể tên repo rồi bỏ cuộc.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Vá triệt để**:
  - Rotate ngay mọi secret từng bị commit (coi như đã lộ), kể cả khi đã xoá khỏi HEAD.
  - Xoá thật: rewrite history (`git filter-repo` / BFG) → xoá **mọi** ref (branch, tag, PR refs)
    → `git gc --prune=now --aggressive` → force-push → bảo GitHub Support purge cache nếu cần.
  - Không commit secret vào file cấu hình dù chỉ trong comment; dùng secret manager/CI secrets.
- 🔒 **Defense-in-depth**:
  - Pre-commit hook + CI secret scanning (gitleaks/trufflehog) chặn ngay từ máy dev.
  - Bật GitHub secret scanning + push protection cho repo public.
  - Review branch trước khi public repo: checklist "mọi branch/tag đã sạch?" — repo public là
    public **toàn bộ** refs, không chỉ `main`.
  - Nguyên tắc: nếu secret từng nằm trong repo public dù 1 giây ⇒ coi như compromised.
