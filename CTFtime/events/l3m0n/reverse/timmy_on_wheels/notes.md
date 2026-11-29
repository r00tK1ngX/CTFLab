# TIMMY ON WHEELS — notes (l3m0nCTF / REV / id 128 / K4n1sh / "The Final Leap" / 0 solves lúc bắt đầu)

## Triage
- Board: https://play.l3m0nctf.xyz/board/timmy_on_wheels — dynamic 500→50, max_attempts=0.
- File: Google Drive `1MNa_LpA6w8hRRcRYHE95cYQqyew6miTt` — phải đi qua trang "virus scan warning"
  (`drive.usercontent.google.com/download?...&confirm=t&uuid=<uuid trong HTML>`), `gdown` chưa cài.
- `timmy.zip` (39 320 480 B) → `Timmy_on_wheels/` = **Unity 6000.5.10f1, IL2CPP, Windows x64**
  (`GameAssembly.dll` 40 MB, `Sad_wheels.exe`, `Sad_wheels_Data/il2cpp_data/Metadata/global-metadata.dat` 7.5 MB).
- Project gốc lộ trong PDB path: `C:\Users\xfini\happy wheels\` — clone Happy Wheels.
- Scene duy nhất: `Sad_wheels_Data/level0` (20 GameObject). Scripts (Assembly-CSharp): `BikeController`,
  `FlagZone`, `SpringMath`, `CameraFollow`, `RiderHead`, `GameInput`.

## Chốt chặn kỹ thuật: metadata version 107
- `metadata.dat` header: magic `AF1BB1FA`, **version = 0x6B = 107** (Unity 6.5).
- `Il2CppDumper v6.7.46` → `ERROR: Metadata file supplied is not a supported version[107]`.
- `Cpp2IL 2022.1.0-pre-release.21` (release mới nhất) → `We support 23-106, got 107`.
- Vá tay version 107→106 chỉ qua được bước parse metadata, rồi chết ở
  `Failed to find code registration or metadata registration!`.
- **Cách chạy được**: build **Cpp2IL development branch** (trong source: `if (version is < 23 or > 108)`).
  ```bash
  /tmp/dotnet-install.sh --channel 10.0 --install-dir ~/.dotnet     # Cpp2IL.csproj cần net10.0
  git clone --depth 1 -b development https://github.com/SamboyCoding/Cpp2IL.git
  export DOTNET_ROOT=$HOME/.dotnet
  dotnet build Cpp2IL/Cpp2IL.csproj -c Release -f net10.0
  dotnet Cpp2IL.dll --game-path <dir> --exe-name Sad_wheels --output-as diffable-cs --output-to dump_cs
  dotnet Cpp2IL.dll ... --output-as isil --output-to dump_isil    # cần ISIL để đọc thân hàm
  ```
  `diffable-cs` chỉ cho khung class/method; **phải dùng `isil`** mới có logic.

## Bản đồ logic (từ ISIL)
- `BikeController`: MaxMotorSpeed 1000, MotorTorque 800, LeanTorque 10, **JumpForce 6**, Gravity -9.81;
  `slip` = độ trượt bánh, `crashed` khi va đầu.
- Điều khiển (chuỗi literal trong metadata): `up = gas   down = brake   left/right = lean   space = hop (once)   R = restart`.
- `FlagZone.OnTriggerEnter2D`:
  1. `_flag != ""` ⇒ return (chỉ tính 1 lần).
  2. `bike == null` ⇒ return; `bike.crashed` ⇒ `_flag = "s0_cl0s3_but_n0t_qu1t3_th3r3"`.
  3. chọn curve: `slip > 1` → **F0**; ngược lại `Physics2D.gravity.y > -9.8` → **F1**; còn lại → **F2**.
  4. `_flag = SpringMath.Settle(curve, A, B, Salt)`.
- `SpringMath.Settle(curve, height, angle, stiffness)` (xorshift32):
  ```
  seed  = (height * 73856093) ^ (angle * 19349663)        # int32 wrap
  state = seed ^ stiffness ; if (seed == stiffness) state = 0x9E3779B9
  for c in curve: state ^= state<<13; state ^= state>>17; state ^= state<<5
                  out[i] = (state & 0xFF) ^ c            # 'shr' = logic shift
  ```
- Các getter (chính là "khoá"):
  | Getter | Công thức | Giá trị lấy từ scene |
  | :--- | :--- | :--- |
  | `A` (height) | `(int)(FlagZone.transform.position.y * 100f)` | FlagZone nằm trên `ramp (2)`, **world** y = 3.0000 (cha là `level` (−2.3985, −1.198)) ⇒ **300** |
  | `B` (angle) | `(int)(_ramp.eulerAngles.z * 500f / 3f)` | `_ramp` = Transform `ramp`, z = 15° ⇒ **2500** |
  | `Salt` (stiffness) | `(uint)(_suspension.suspension.m_Frequency * 2000f)` | WheelJoint2D trên `Frame`, frequency 5.0 ⇒ **10000** |

## 3 curve trong `<PrivateImplementationDetails>` (static ctor gán F2/F0/F1 = +0x0/+0x8/+0x10)
| Curve | Bytes | Decode với (300, 2500, 10000) | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| **F2** (28) | `98 6D 12 DD DF CB 41 61 95 DC EE 4B 38 C5 9A 1E 20 5E 52 58 2C 49 2F DA 40 3F EC 14` | `gr4v1ty_1s_ju5t_4_sugg3st10n` | **FLAG**, chỉ nhánh chơi thật |
| F0 (20) | `8B 77 12 DF B1 C8 0C 4D FB 9F DF 12 12 92 DF 26 4B 69 11 5D` | `th4t_w4s_0n3_b1g_h0p` | decoy khi slip > 1 (hop/hack bánh) |
| F1 (31) | `91 2E 45 98 B1 CB 4A 47 FB CD C4 55 12 97 9C 75 62 30 55 54 14 40 2F DF 07 7C 83 16 B2 36 38` | `n1c3_try_but_gr4v1ty_n3v3r_l13s` | decoy khi sửa gravity |

⇒ **L3m0n{gr4v1ty_1s_ju5t_4_sugg3st10n}**

## Bẫy đã né
- `strings global-metadata.dat` có `rwrxvtss0_cl0s3_but_n0t_qu1t3_th3r3s_` + `you made the leap` +
  chuỗi hướng dẫn điều khiển. Chuỗi "close but not quite" là thông báo khi **crash** (DebugFlag),
  không phải flag; "rwrxvtss0" chỉ là rác leet của tác giả, đừng đi giải mã nó.
- **Toạ độ phải là WORLD**: `ramp (2)` là con của `level`; local y 4.198 → world y 3.0. Dùng local ⇒
  A=419 và mọi output thành rác (đã sai 1 vòng vì chuyện này).
- `Transform.eulerAngles` là số **float32 sau khi Unity quy đổi từ quaternion**, không phải
  `2*atan2(qz,qw)`: giá trị thô 14.999999 cho B=2499 (rác), công thức `atan2(2(qxqy+qwqz), qw²+qx²−qy²−qz²)`
  làm tròn ra 15.0 ⇒ B=2500 (đúng). Luôn tự kiểm chứng bằng "output có printable ASCII không".
- Fix gravity để nhảy cao ⇒ rơi vào nhánh F1 ⇒ decoy. Muốn flag thật phải giữ gravity −9.81 và slip ≤ 1
  (ví dụ sửa **scene** — dời platform/ramp — chứ không sửa physics).

## Nộp
`POST /api/v1/challenges/attempt {"challenge_id":128,"submission":"L3m0n{gr4v1ty_1s_ju5t_4_sugg3st10n}"}`
→ `status: correct`, value 479. Read-back: `solved_by_me=true`, place 98th, score 2996.

## Artifact
- `src/Timmy_on_wheels/dump_cs/DiffableCs/Assembly-CSharp/*.cs` (khung class)
- `src/Timmy_on_wheels/dump_isil/IsilDump/Assembly-CSharp/{FlagZone,SpringMath,BikeController}.txt` (ISIL)
- `solve.py`: tự đọc `level0` bằng UnityPy để suy ra A/B/Salt (world transform + suspension freq),
  port `Settle`, decode cả 3 curve, in flag. Fallback hằng đo được nếu thiếu UnityPy.
