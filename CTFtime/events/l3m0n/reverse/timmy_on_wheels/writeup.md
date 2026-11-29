---
title: "TIMMY ON WHEELS — flag sinh từ toạ độ scene + xorshift32, nhánh chống-cheat chọn curve"
ctf_event: "l3m0n"
category: "rev"
difficulty: "medium"
points: 479
date: "2026-11-28"
operator: "r00tK1ngX"
flag: "L3m0n{gr4v1ty_1s_ju5t_4_sugg3st10n}"
tags: [rev, unity, il2cpp, cpp2il, scene-analysis, decoy-flag]
---

# 🚩 [WRITEUP] TIMMY ON WHEELS (REV) — "The Final Leap"

## 01. TỔNG QUAN TÁC CHIẾN (EXECUTIVE SUMMARY)

Game Unity 6 (**6000.5.10f1, IL2CPP, x64**) — một bản clone Happy Wheels. Level cuối "không thể thắng"
bằng physics, nhưng **không cần chơi**: flag không phải hằng số, nó được sinh lúc Timmy chạm vùng đích
bởi `SpringMath.Settle(curve, A, B, Salt)` với:

- `A = (int)(FlagZone.transform.position.y * 100)` = **300** (world y, cha `level`)
- `B = (int)(_ramp.eulerAngles.z * 500 / 3)` = **2500** (ramp xoay 15°)
- `Salt = (uint)(_suspension.suspension.frequency * 2000)` = **10000**

Và `SpringMath` là **xorshift32 XOR với 3 mảng byte nhúng trong `<PrivateImplementationDetails>`**.
`FlagZone` chọn mảng theo điều kiện chống-cheat: slip > 1 → curve "hop", gravity bị sửa → curve
"gravity never lies", chơi thật → curve thật. Chỉ nhánh thật in ra flag:

```text
L3m0n{gr4v1ty_1s_ju5t_4_sugg3st10n}
```

- **Mục tiêu**: đưa Timmy lên platform ⇒ game tự tính & hiện flag ("you made the leap\n" + flag).
- **Điểm khó thật**: không phải gameplay mà là **dựng lại toolchain cho IL2CPP metadata v107** + đọc scene.

---

## 02. TRINH SÁT & MỔ XẺ (RECON & ROOT CAUSE ANALYSIS)

### A. Triage
```bash
file timmy.zip                 # 39 MB, Unity build Windows
ls Timmy_on_wheels/
# GameAssembly.dll (40 MB)  Sad_wheels.exe  Sad_wheels_Data/{level0, sharedassets0.assets,
#   il2cpp_data/Metadata/global-metadata.dat, ...}
strings -a Sad_wheels_Data/globalgamemanagers | head -20     # 6000.5.10f1, company "L3m0n"
xxd -l 8 .../global-metadata.dat                              # af1bb1fa 6b000000  -> version 107
```
`strings global-metadata.dat` cho biết ngay "khung" của bài:
`up = gas   down = brake   left/right = lean   space = hop (once)   R = restart`,
`you made the leap`, và một chuỗi nghi vấn `rwrxvtss0_cl0s3_but_n0t_qu1t3_th3r3s_`.

### B. Điểm gãy 1 — toolchain
| Tool | Kết quả |
| :--- | :--- |
| Il2CppDumper 6.7.46 | `ERROR: Metadata file supplied is not a supported version[107]` |
| Cpp2IL 2022.1.0-pre-release.21 (latest release) | `We support 23-106, got 107` |
| Vá version 107→106 | parse được metadata nhưng `Failed to find code registration or metadata registration!` (layout khác) |
| **Cpp2IL `development` build từ source (.NET 10 SDK)** | **OK** — source có `if (version is < 23 or > 108)` |

### C. Điểm gãy 2 — đọc đúng "khoá" từ scene
`FlagZone` gắn trên `ramp (2)`, **là con của `level`**. Toạ độ local y = 4.198 nhưng **world** y = 3.0
(`level` ở y = −1.198). Dùng local ⇒ `A = 419`, decode ra rác (đây là lần sai đầu tiên).
Tương tự `Transform.eulerAngles` là kết quả quy đổi float32 từ quaternion: `2·atan2(qz,qw)` cho
14.999999 ⇒ `B = 2499` (rác); công thức Unity `atan2(2(qx·qy+qw·qz), qw²+qx²−qy²−qz²)` cho đúng
15.0 ⇒ `B = 2500`.

---

## 03. TƯ DUY NGƯỜI RA ĐỀ (AUTHOR MINDSET & INTENT)

- 🎯 **Ý đồ**: dạy đọc **game Unity IL2CPP** như một hệ thống — code (GameAssembly) + dữ liệu (scene assets)
  phải ghép lại mới ra đáp án. Flag không nằm trong binary; nó là **hàm của dữ liệu scene**.
- 🧠 **Thiết kế chống-cheat rất đẹp**: `OnTriggerEnter2D` fork 3 nhánh bằng các dấu hiệu "người chơi đã can thiệp":
  - `slip > 1` (bánh trượt/bốc đầu do hop bất thường) → `th4t_w4s_0n3_b1g_h0p`
  - `Physics2D.gravity.y > -9.8` (ai đó sửa trọng lực để nhảy cao) → `n1c3_try_but_gr4v1ty_n3v3r_l13s`
  - chơi thật → `gr4v1ty_1s_ju5t_4_sugg3st10n`
  Tức là solver "hack gravity" (đường dễ nhất) sẽ nhận **decoy có nội dung mỉa mai chính hành vi đó**.
- 🕳️ **Bẫy phụ**: chuỗi `rwrxvtss0_cl0s3_but_n0t_qu1t3_th3r3s_` / `s0_cl0s3_but_n0t_qu1t3_th3r3` chỉ là
  thông báo khi **crash**; `you made the leap` là tiêu đề OnGUI. Đi giải mã "rwrxvtss0" là mất thời gian.
- ⚡ **Intended vs Unintended**: intended = sửa **scene** (dời platform/ramp) để lên được mà không đổi
  physics ⇒ nhánh thật. Unintended (đường tôi đi) = **tính flag tĩnh**, vẫn qua đúng nhánh F2 nên không
  phải "vượt rào" — chỉ cần đọc đúng scene + port đúng hàm.

---

## 04. QUY TRÌNH KHAI THÁC CHI TIẾT

1. **Tải file** qua trang confirm của Google Drive (`uuid` trong HTML + `confirm=t`).
2. **Nhận diện**: Unity 6000.5.10f1 / IL2CPP / metadata **v107**.
3. **Dump**: build Cpp2IL `development` (net10.0) → `--output-as diffable-cs` để lấy cây class, rồi
   `--output-as isil` để lấy thân hàm (dLL stub không có logic).
4. **Đọc code** (`Assembly-CSharp`): `FlagZone.OnTriggerEnter2D`, `SpringMath.Settle`, các getter `A/B/Salt`.
5. **Đọc scene** (`level0` bằng UnityPy): FlagZone ⇒ GameObject `ramp (2)` ⇒ **world** y = 3.0;
   `_ramp` ⇒ `ramp` xoay 15°; `_suspension` ⇒ WheelJoint2D trên `Frame`, frequency 5.0.
6. **Port Settle** (int32 wrap + `shr` logic) và decode 3 curve ⇒ nhánh F2 ra flag; 2 nhánh kia ra decoy.
7. **Nộp & read-back**: `status: correct`, value 479, `solved_by_me=true`, place 98th, score 2996.

### 💻 PoC (`./solve.py`, tự đọc scene)
```text
[*] scene: FlagZone.worldY=3.0000  suspension.frequency=5.0
[*] A=(int)(y*100)=300   B=(int)(eulerZ*500/3)=2500   Salt=(uint)(freq*2000)=10000
  F0 (slip>1)        'th4t_w4s_0n3_b1g_h0p'
  F1 (gravity sửa)   'n1c3_try_but_gr4v1ty_n3v3r_l13s'
  F2 (chơi thật)     'gr4v1ty_1s_ju5t_4_sugg3st10n'
[FLAG] L3m0n{gr4v1ty_1s_ju5t_4_sugg3st10n}
```

---

## 05. CHIẾN LỢI PHẨM & CỜ ĐÃ CHIẾM ĐOẠT (FLAG CAPTURE)

```text
L3m0n{gr4v1ty_1s_ju5t_4_sugg3st10n}
```

Ba thông điệp giải mã được (cùng khoá 300/2500/10000, chỉ khác curve):
`th4t_w4s_0n3_b1g_h0p` (slip > 1) · `n1c3_try_but_gr4v1ty_n3v3r_l13s` (gravity bị sửa) ·
`gr4v1ty_1s_ju5t_4_sugg3st10n` (**chơi thật — flag**).

---

## 06. KIẾN THỨC VÀ BÀI HỌC RÚT RA

- 🧠 **Unity 6.5 / IL2CPP metadata v107** chưa có trong release tool nào: Il2CppDumper 6.7.46 và
  Cpp2IL pre.21 đều dừng ở 106. Build `development` của Cpp2IL với .NET 10 SDK là đường ngắn nhất
  (`dotnet build Cpp2IL/Cpp2IL.csproj -c Release -f net10.0`, nhớ `DOTNET_ROOT`).
- 🧠 **`diffable-cs` không có thân hàm** — phải `--output-as isil` mới đọc được logic.
- 🛠️ **Toạ độ trong Unity là local trong asset**: luôn dựng lại world transform theo `m_Father`
  trước khi so với hằng số trong code. (Sai chỗ này tốn một vòng debug.)
- 🛠️ **`Transform.eulerAngles` ≠ 2·atan2(qz,qw)**: dùng công thức ma trận Unity rồi làm tròn như float32;
  hoặc tự kiểm chứng bằng "output phải là ASCII in được".
- 🧠 **Flag sinh từ dữ liệu**: khi binary không có chuỗi flag, tìm hàm `X(curve, params)` và đọc params
  từ scene — nhanh hơn nhiều so với chạy game (nhất là game Windows-only, không có Wine).
- ⚠️ **Decoy có ngữ nghĩa**: hai curve phụ chứa đúng lời mỉa mai hành vi cheat ⇒ nếu flag đọc ra mà
  "có vẻ đang bị chửi" thì gần như chắc chắn sai nhánh.

---

## 07. GÓC NHÌN PHÒNG THỦ (REMEDIATION & SECURE DESIGN)

- 🛡️ **Về anti-cheat**: fork theo `slip`/`gravity` chỉ chặn được các can thiệp *thô*. Nó không chặn
  sửa **scene** (dời platform) — đúng như intended solve. Anti-cheat dựa trên "trạng thái vật lý"
  phải kèm kiểm tra **tính toàn vẹn asset** (hash scene/asset bundle) chứ không chỉ số liệu runtime.
- 🔒 **Defense-in-Depth**:
  1. Ký/verify asset bundle + scene trước khi load; so hash với manifest.
  2. Không suy flag từ **dữ liệu tĩnh đọc được** (toạ độ object): nếu buộc phải thế, trộn thêm secret
     nằm trong server hoặc derive từ session.
  3. Với build IL2CPP: bật **metadata encryption**/stripping tuỳ chọn và chấp nhận rằng RE vẫn làm được —
     coi client là untrusted, đừng đặt bí mật chỉ ở client.
  4. Log/telemetry: ghi lại các lần trigger zone kèm `gravity`, `slip`, hash asset để phát hiện
     "thắng mà vật lý không đổi" (dấu hiệu sửa scene).
