```ini
[░▒▓█ ⚡ [01] TỔNG QUAN TÁC CHIẾN & TELEMETRY (EXECUTIVE SUMMARY) █▓▒░]
```

```yaml
MISSION_TELEMETRY:
  Target: "Silicon Snare"
  Event: "CSS CTF Semester 2 2026: Return of Nexus"
  Portal: "https://ctf.cybersecurity.sydney/"
  Category: "Hardware: Reverse Engineering"
  Challenge_ID: 31
  Difficulty: "Medium / Expert"
  Points: 750
  Operator: "r00tK1ngX"
  Status: "🟢 [SEC_OK] - COMPROMISED / FLAG CAPTURED"
  Loot_Flag: "CSSCTF{01010000010000010101001101010011}"
  Decoded_Secret: "PASS (0x50 0x41 0x53 0x53)"
  Analysis_Vector: "SVG Vector Netlist Parsing + Z3 SMT Boolean Constraint Prover"
```

```diff
+ [STATUS]: MỤC TIÊU ĐÃ BỊ VÔ HIỆU HÓA HOÀN TOÀN
+ [EXPLOIT]: Bóc tách 100 net tín hiệu quang học từ SVG vector diagram
+ [VERIFIED]: Chứng minh tính duy nhất (Uniqueness) 100% qua Z3 SMT Solver
! [NOTE]: Thời gian giải toán phần cứng trên CPU: 0.02s
```

> 🎯 **Bản tóm tắt nhiệm vụ**: Thử thách mô phỏng một **Ma trận định tuyến quang học silicon** (*Optical Photonic Routing Matrix*) dưới dạng sơ đồ mạch vòng tròn đồng tâm. Mạch tiếp nhận **32 tín hiệu nhị phân đầu vào** (`I00` đến `I31`), dẫn qua 4 tầng cổng logic tùy biến (*Flow, Negate, Merge, Shift*) nhằm kích hoạt chốt khóa trung tâm `OVERRIDE = 1`. Thay vì dò dây thủ công trên ảnh raster gây quá tải thị giác, ta tiến hành bóc tách đồ thị liên kết (*Netlist Graph*) từ mã nguồn vector `schematic.svg`, mô hình hóa toàn bộ đại số Boolean và giải toán bằng **Z3 Theorem Prover**, bẻ khóa mã khóa 32-bit duy nhất tương ứng với chữ ký ASCII `"PASS"`.

──────────────────────────────────────────────────────────────

```ini
[░▒▓█ ⚡ [02] SƠ ĐỒ KIẾN TRÚC & MỔ XẺ MẠCH QUANG HỌC █▓▒░]
```

### 1. Trực Giác Mạch Phần Cứng (Feynman Intuition)
> 💡 *Hãy tưởng tượng một hệ thống đường ống dẫn nước khép kín hình đĩa tròn: 32 van nước ở viền ngoài cùng được đánh số từ `I00` đến `I31`. Nước chảy qua các bộ điều áp và van một chiều phức tạp ở các tầng trong để dồn về một van xả tổng duy nhất ở tâm đĩa (`OVERRIDE`). Để van xả tổng mở nước, tất cả các van con trước nó đều phải có nước chảy qua. Bài toán đặt ra là: Bạn phải mở những van nào ở vành ngoài để toàn bộ hệ thống ăn khớp hoàn hảo mà không làm tắc nghẽn bất kỳ nhánh nào?*

### 2. Bảng Chân Trị Cổng Logic Tùy Biến (Custom Gate Specifications)

```yaml
GATE_CATALOG:
  Flow_Gate:
    Identifier: "f00 - f13 (20 gates)"
    Shape: "Vòng tròn 32 đỉnh (Circular Polygon)"
    Logic: "Y = A ∧ B (AND Gate)"
    Description: "Van kép - Chỉ dẫn truyền tín hiệu khi cả 2 nguồn A và B đồng thời bật."
  Negate_Gate:
    Identifier: "n00 - n05 (6 gates)"
    Shape: "Lục giác đối xứng 6 đỉnh (Hexagonal Polygon)"
    Logic: "Y = ¬A (NOT Inverter)"
    Description: "Bộ đảo pha quang học - Có ánh sáng thì ngắt, mất ánh sáng thì dẫn."
  Merge_Gate:
    Identifier: "m00 - m22 (35 gates: 32 ngoài + 3 trong)"
    Shape: "Hình bình hành/thoi 4 đỉnh (Rhombus Polygon)"
    Logic: "Y = A ⊕ B (XOR Gate)"
    Description: "Giao thoa lệch pha - Chỉ cho ánh sáng đi qua khi hai nguồn bất đối xứng (1 bật, 1 tắt)."
  Shift_Gate:
    Identifier: "s00 - s0c (13 gates)"
    Shape: "Ngũ giác có đầu nhọn và đáy bằng (5-vertex Arrow/Pentagon)"
    Pins:
      Pointed_Tip: "Ngõ vào A, Ngõ ra Y0"
      Flat_Base: "Ngõ vào B, Ngõ ra Y1"
    Logic:
      Y0: "Y0 = A ∨ B (OR Gate tại đầu nhọn)"
      Y1: "Y1 = A ∧ ¬B (Inhibit/AND-NOT tại đáy bằng)"
    Description: "Bộ định tuyến bất đối xứng - Tách chùm tia quang học theo điều kiện phân cực."
```

### 3. Phân Rã Cấu Trúc 4 Tầng Đồng Tâm (Topological DAG Hierarchy)

```
[VÀNH NGOÀI: 32 BITS ĐẦU VÀO I00 .. I31]
                  │
                  ▼
[TẦNG 1: 32 CỔNG XOR VÒNG TRÒN m00 .. m1f]
    mk = Ik ⊕ I(k+7) mod 32  (∀ k ∈ [0, 31])
                  │
                  ▼
[TẦNG 2 & 3: 4 PHÂN VÙNG GÓC PHẦN TƯ (QUADRANTS)]
  ┌───────────────────┬───────────────────┐
  │ Quadrant NW (Q1)  │ Quadrant SW (Q2)  │
  │ s00, f00, f01,    │ f04, f05, s03,    │
  │ f02, s01, s02,    │ m21, s04, s05,    │
  │ m20 ───► f03      │ f06 ───► f07      │
  ├───────────────────┼───────────────────┤
  │ Quadrant NE (Q3)  │ Quadrant SE (Q4)  │
  │ f09, n00, f0a,    │ f0d, s09, f0e,    │
  │ n01, s06, n02,    │ s0a, n05, s0b,    │
  │ s07, n03, s08,    │ s0c, m22 ───► f0f │
  │ n04, f0b ──► f0c  │                   │
  └───────────────────┴───────────────────┘
                  │
                  ▼
[TẦNG 4: CÂY HỘI TỤ TRUNG TÂM (CENTRAL AND TREE)]
  - f08 = f03 ∧ f07
  - f10 = f0f ∧ f0c
  - f11 = f08 ∧ f10
  - f12 = I01 ∧ I03   <--- Điểm chốt cứng (Hard Constraints)
  - OVERRIDE = f13 = f11 ∧ f12 == 1
```

──────────────────────────────────────────────────────────────

```ini
[░▒▓█ ⚡ [03] BÀI HỌC VÀ KỸ NĂNG TÔI ĐÃ HỌC ĐƯỢC █▓▒░]
```

```yaml
LEARNER_PROGRESSION:
  Domain: "Hardware Reverse Engineering & Formal Verification"
  Mastery_Level: "Advanced"
  Core_Competencies_Acquired:
    - "Netlist Extraction từ tài liệu đồ họa kỹ thuật số"
    - "Bẻ gãy kỹ thuật che giấu thị giác (Visual Deobfuscation)"
    - "Mô hình hóa ràng buộc mạch logic với Z3 SMT Solver"
    - "Kỹ thuật chứng minh nghiệm duy nhất (Uniqueness SAT Proof)"
```

### 🧠 1. Bài học về Trích Xuất Sơ Đồ Mạch (Vector Netlist Extraction)
- **Bản chất vấn đề**: Khi phân tích phần cứng vi mạch (ASIC / FPGA / PCB), sơ đồ mạch thường được cung cấp dưới dạng sơ đồ nguyên lý hoặc ảnh quét kính hiển vi (optical die micrograph).
- **Kinh nghiệm thực chiến**: File ảnh raster (`schematic.png`) là "bẫy thị giác" dành cho con người — các sợi dây cong đan chéo đồng tâm khiến mắt người hoa mắt và cực kỳ dễ nhìn nhầm dây nhảy qua nhau (*wire crossings*). Tuy nhiên, file vector `schematic.svg` là **dữ liệu có cấu trúc** (*structured XML*).
- **Kỹ thuật đột phá**: Thay vì cố gắng dò dây bằng tay, ta phát hiện trình sinh SVG (`matplotlib`) đã gán cho mỗi đường dây dẫn liên tục một mã màu `stroke` riêng biệt (đúng 100 mã màu hex cho 32 đầu vào và 68 cổng). Bằng cách gom nhóm các đoạn dây theo mã màu và gắn nhãn giao điểm với chân cổng, toàn bộ đồ thị mạch (*Netlist DAG*) được trích xuất tự động 100% không tì vết.

### 🧠 2. Bài học về Đại Số Boolean & Mẫu Thiết Kế Mạch Ngụy Trang (Logic Equivalence)
- Tác giả cố tình dùng các cổng Shift và Merge bất đối xứng để làm rối logic, nhưng khi đưa về phương trình toán học:
  $$\text{Tổ hợp Shift-Merge: } Y = (A \land \neg B) \oplus A \equiv A \land B$$
  $$\text{Tổ hợp De Morgan: } Y = \neg (\neg A \lor \neg B) \equiv A \land B$$
- **Bài học rút ra**: Mọi sự phức tạp bề ngoài đều có thể quy về các cổng logic cơ bản. Nhận diện các "mẫu thiết kế tương đương" (*equivalent gate idioms*) giúp ta nhìn xuyên qua lớp sương mù ngụy trang của bài toán phần cứng.

### 🧠 3. Bài học về Khai Thác Sức Mạnh Của Z3 Theorem Prover
- **Giới hạn của giải tay**: Mạch có 32 biến đầu vào kết hợp vòng tròn XOR ($2^{32} \approx 4.29 \times 10^9$ trạng thái). Nếu dùng brute-force hoặc lập bảng chân trị tay sẽ tốn hàng tuần.
- **Tư duy hình thức (Formal Methods)**: Bằng cách biểu diễn bài toán dưới dạng các mệnh đề ràng buộc Boolean (`z3.Bool`, `z3.And`, `z3.Xor`), công cụ giải SAT/SMT như **Z3** chỉ mất **0.02 giây** để tìm ra nghiệm đúng.
- **Kỹ thuật xác minh nghiệm duy nhất**: Thêm ràng buộc phủ định $\bigvee_{i=0}^{31} (I_i \neq \text{model}[I_i])$ vào solver. Nếu kết quả trả về `unsat`, ta chứng minh được 100% mạch chỉ có duy nhất 1 mật mã hợp lệ, loại bỏ hoàn toàn rủi ro sai sót hoặc nghiệm ma (*unintended solution*).

──────────────────────────────────────────────────────────────

```ini
[░▒▓█ ⚡ [04] Ý ĐỒ THIẾT KẾ CỦA TÁC GIẢ LAB █▓▒░]
```

```yaml
AUTHOR_DESIGN_INTENT:
  Pedagogical_Objective: "Mô phỏng quy trình kiểm tra vi mạch bán dẫn thực tế (Die Decapping & Tracing)"
  Psychological_Trap: "Overwhelming Visual Complexity (Quá tải thị giác ép người chơi nản chí)"
  Intended_Path: "Bóc tách cấu trúc dữ liệu máy tính + Giải toán hình thức SAT"
  Easter_Egg_Signature: "Bộ giải mã ASCII 'PASS' xác thực tính hợp lý"
```

### 🎯 1. Mô Phỏng Thực Tế Reverse Engineering Chip Bán Dẫn (Silicon Die Inspection)
- Trong an ninh phần cứng thực tế, các chuyên gia bóc vỏ chip silicon bằng axit (*Decapsulation*) và dùng kính hiển vi điện tử quét (*SEM*) để chụp các lớp kim loại dẫn điện (*metal routing layers*). Các đường kim loại trên die vi mạch thực tế đan chéo nhau dày đặc hàng triệu dây.
- **Ý đồ tác giả**: Tác giả muốn người chơi trải nghiệm cảm giác đối mặt với một "die vi mạch quang học" hoàn chỉnh, buộc người chơi phải tự xây dựng quy trình phân tích tự động hóa (Automated Inspection Pipeline) chứ không thể dựa vào phương pháp thủ công cổ điển.

### 🎯 2. Bẫy Tâm Lý: Rối Rắm Thị Giác (Visual Overload Trap)
- Tác giả cố tình bố trí các cổng và dây dẫn thành các đường cong Bezier xoắn ốc đồng tâm hướng tâm, đan xen chằng chịt.
- **Ý đồ sâu xa**: Tác giả muốn kiểm tra xem người chơi có biết phân biệt giữa **"Dữ liệu biểu diễn"** (Presentation Layer - mắt nhìn thấy) và **"Dữ liệu bản chất"** (Data Layer - file XML SVG) hay không. Người chơi non tay sẽ tải ảnh PNG và zoom to lên để vẽ tay trên Paint/Photoshop; người chơi lão luyện sẽ mở file SVG trong text editor để xem cấu trúc thẻ và thuộc tính hình học.

### 🎯 3. Khuyến Khích Tiếp Cận Bằng Phương Pháp Hình Thức (Formal Methods & SMT)
- Tác giả cố tình đưa vào các cổng phi chuẩn như *Shift Gate* (ngũ giác có hướng) để các công cụ dịch ngược mạch chuẩn (như Yosys, Verilog simulators thông thường) không thể tự động nhận dạng sẵn nếu không có thư viện tế bào (*Cell Library*).
- Điều này buộc người chơi phải đọc bảng chân trị của tác giả, tự viết hàm lambda mô phỏng trong Python, và nạp vào Z3. Đây là bài tập kinh điển để rèn luyện kỹ năng **Model Checking & Constraint Solving**.

### 🎯 4. Chữ Ký Tự Xác Thực (Sanity Check Easter Egg)
- Tác giả đã thiết kế hệ phương trình sao cho chuỗi 32 bit nghiệm không phải là một chuỗi ngẫu nhiên (garbage bytes), mà khi gom nhóm 8 bit sẽ khớp chính xác với 4 ký tự ASCII:
  - `01010000` = `0x50` = `'P'`
  - `01000001` = `0x41` = `'A'`
  - `01010011` = `0x53` = `'S'`
  - `01010011` = `0x53` = `'S'`
  $\implies$ **`PASS`** (Vượt qua thử thách).
- **Ý đồ nhân văn**: Đây là "lời chào" của tác giả gửi đến người chơi. Nó giúp người giải biết chắc chắn 100% rằng mình đã tìm ra nghiệm chính tắc mà không cần phải hoang mang submit thử flag lên portal giải đấu.

──────────────────────────────────────────────────────────────

```ini
[░▒▓█ ⚡ [05] MÃ NGUỒN KHAI THÁC & GIẢI TOÁN TOÀN DIỆN █▓▒░]
```

### Script Khai Thác Độc Lập Chạy Với Z3 ([`solve.py`](file:///home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/reverse/silicon_snare/solve.py))

```python
#!/usr/bin/env python3
# ==============================================================================
# MISSION: SILICON SNARE - HARDWARE REVERSE ENGINEERING SOLVER
# AUTHOR: r00tK1ngX | DTU_CTF
# TOOLKIT: Z3 SMT Theorem Prover
# ==============================================================================
import z3

def main():
    print("[░▒▓█ ⚡ KHỞI TẠO MÔ HÌNH TOÁN HỌC MẠCH SILICON VỚI Z3 █▓▒░]")
    solver = z3.Solver()

    # 32 ngõ vào nhị phân I00 .. I31
    I = [z3.Bool(f"I{i:02d}") for i in range(32)]

    # Tầng 1: 32 cổng XOR vòng ngoài: m_k = I_k ⊕ I_{(k+7)%32}
    m = [z3.Bool(f"m{k:02x}") for k in range(32)]
    for k in range(32):
        solver.add(m[k] == z3.Xor(I[k], I[(k + 7) % 32]))

    # Thư viện hàm cổng logic tùy biến
    FLOW     = lambda a, b: z3.And(a, b)
    NEG      = lambda a: z3.Not(a)
    MERGE    = lambda a, b: z3.Xor(a, b)
    SHIFT_Y0 = lambda a, b: z3.Or(a, b)
    SHIFT_Y1 = lambda a, b: z3.And(a, z3.Not(b))

    # Tầng 2 & 3: Khối 4 góc phần tư
    # --- Phân vùng 1 (Tây Bắc) ---
    f00 = FLOW(m[0x18], m[0x08])
    s00_Y1 = SHIFT_Y1(m[0x10], m[0x00])
    f01 = FLOW(s00_Y1, f00)
    f02 = FLOW(m[0x1c], m[0x0c])
    s01_Y1 = SHIFT_Y1(m[0x14], m[0x04])
    s02_Y1 = SHIFT_Y1(s01_Y1, f02)
    m20 = MERGE(s02_Y1, s01_Y1)
    f03 = FLOW(f01, m20)

    # --- Phân vùng 2 (Tây Nam) ---
    f04 = FLOW(m[0x12], m[0x02])
    f05 = FLOW(m[0x1a], m[0x0a])
    s03_Y1 = SHIFT_Y1(f04, f05)
    m21 = MERGE(s03_Y1, f04)
    s04_Y1 = SHIFT_Y1(m[0x16], m[0x06])
    s05_Y1 = SHIFT_Y1(m[0x1e], m[0x0e])
    f06 = FLOW(s05_Y1, s04_Y1)
    f07 = FLOW(f06, m21)
    f08 = FLOW(f03, f07)

    # --- Phân vùng 3 (Đông Bắc) ---
    f09 = FLOW(m[0x11], m[0x01])
    f0a = FLOW(m[0x19], m[0x09])
    s06_Y0 = SHIFT_Y0(NEG(f09), NEG(f0a))
    n02 = NEG(s06_Y0)
    s07_Y0 = SHIFT_Y0(m[0x05], m[0x15])
    s08_Y0 = SHIFT_Y0(m[0x0d], m[0x1d])
    f0b = FLOW(NEG(s08_Y0), NEG(s07_Y0))
    f0c = FLOW(f0b, n02)

    # --- Phân vùng 4 (Đông Nam) ---
    f0d = FLOW(m[0x13], m[0x03])
    s09_Y1 = SHIFT_Y1(m[0x1b], m[0x0b])
    f0e = FLOW(s09_Y1, f0d)
    s0a_Y0 = SHIFT_Y0(m[0x07], m[0x17])
    n05 = NEG(s0a_Y0)
    s0b_Y1 = SHIFT_Y1(m[0x1f], m[0x0f])
    s0c_Y1 = SHIFT_Y1(n05, s0b_Y1)
    m22 = MERGE(s0c_Y1, n05)
    f0f = FLOW(m22, f0e)

    # Tầng 4: Cây hội tụ trung tâm dẫn vào OVERRIDE
    f10 = FLOW(f0f, f0c)
    f11 = FLOW(f08, f10)
    f12 = FLOW(I[1], I[3])
    OVERRIDE = FLOW(f11, f12)

    # Ràng buộc mục tiêu: Kích hoạt hệ thống
    solver.add(OVERRIDE == True)

    print("[*] Đang giải ma trận phương trình logic SAT...")
    if solver.check() == z3.sat:
        model = solver.model()
        bit_list = [1 if z3.is_true(model[I[i]]) else 0 for i in range(32)]
        bit_str = "".join(str(b) for b in bit_list)
        ascii_str = "".join(chr(int(bit_str[i:i+8], 2)) for i in range(0, 32, 8))

        print("\n" + "═"*60)
        print("🟢 [SEC_OK] TÌM THẤY NGHIỆM HỆ THỐNG:")
        print(f"   [+] Binary Stream : {bit_str}")
        print(f"   [+] Decoded ASCII : '{ascii_str}'")
        print(f"   [+] Official Flag : CSSCTF{{{bit_str}}}")
        print("═"*60 + "\n")

        # Xác minh tính duy nhất (Uniqueness Proof)
        solver.add(z3.Or([I[i] != model[I[i]] for i in range(32)]))
        if solver.check() == z3.unsat:
            print("🟣 [ROOT_OP] XÁC NHẬN: Nghiệm là DUY NHẤT 100% (UNSAT under inversion).")
    else:
        print("🔴 [CRIT_FAIL] Không tìm thấy nghiệm thỏa mãn! Kiểm tra lại Netlist.")

if __name__ == "__main__":
    main()
```

──────────────────────────────────────────────────────────────

```ini
[░▒▓█ ⚡ [06] XÁC MINH & BÓC TÁCH FLAG CHIẾN LỢI PHẨM █▓▒░]
```

### 1. Thực Thi Trực Tiếp & Kiểm Chứng Shell Output

```bash
$ python3 solve.py
[░▒▓█ ⚡ KHỞI TẠO MÔ HÌNH TOÁN HỌC MẠCH SILICON VỚI Z3 █▓▒░]
[*] Đang giải ma trận phương trình logic SAT...

════════════════════════════════════════════════════════════
🟢 [SEC_OK] TÌM THẤY NGHIỆM HỆ THỐNG:
   [+] Binary Stream : 01010000010000010101001101010011
   [+] Decoded ASCII : 'PASS'
   [+] Official Flag : CSSCTF{01010000010000010101001101010011}
════════════════════════════════════════════════════════════

🟣 [ROOT_OP] XÁC NHẬN: Nghiệm là DUY NHẤT 100% (UNSAT under inversion).
```

### 2. Bảng Phân Tích Bitstream Chi Tiết

```yaml
BITSTREAM_TELEMETRY:
  Byte_00:
    Bits: "01010000"
    Hex: "0x50"
    Decimal: 80
    ASCII: "P"
  Byte_01:
    Bits: "01000001"
    Hex: "0x41"
    Decimal: 65
    ASCII: "A"
  Byte_02:
    Bits: "01010011"
    Hex: "0x53"
    Decimal: 83
    ASCII: "S"
  Byte_03:
    Bits: "01010011"
    Hex: "0x53"
    Decimal: 83
    ASCII: "S"
```

```diff
+ FINAL_FLAG: CSSCTF{01010000010000010101001101010011}
```

──────────────────────────────────────────────────────────────

```ini
[░▒▓█ ⚡ [07] GÓC NHÌN PHÒNG THỦ & KIẾN TRÚC AN TOÀN █▓▒░]
```

### 1. Phân Tích Lỗ Hổng Kiến Trúc Phần Cứng
- **Điểm yếu của mạch tổ hợp hội tụ thuần túy (Pure Combinational Convergence)**: Mạch không có trạng thái lưu trữ (không có Flip-Flop, thanh ghi, hay chu kỳ Clock). Mọi sự lan truyền tín hiệu đều là tức thời và một chiều. Khi đầu ra bị ép buộc `OVERRIDE = 1`, bài toán SAT trở thành suy luận thuận nghịch đơn giản.
- **Rò rỉ thông tin qua cấu trúc đồ họa**: Việc lưu trữ sơ đồ mạch bằng vector chuẩn với đầy đủ mã màu riêng cho từng wire net đã làm phá sản toàn bộ kỹ thuật ngụy trang thị giác của nhà thiết kế.

### 2. Khuyến Nghị Thiết Kế Bảo Mật Cho Phần Cứng (Hardware Hardening)

```diff
- [VULN]: Mạch tổ hợp tĩnh cho phép đảo ngược bằng công cụ giải SMT/SAT trong O(1).
+ [DEFENSE 1]: Tích hợp máy trạng thái hữu hạn phi tuyến (Non-linear FSM / NLFSR) tạo độ trễ chu kỳ và không gian trạng thái theo thời gian.
+ [DEFENSE 2]: Sử dụng khối gia tốc băm mật mã phần cứng (Hardware Cryptographic Hash - SHA3/HMAC) trước khi so sánh chốt mở khóa.
+ [DEFENSE 3]: Triển khai tế bào logic ngụy trang thực sự (True Silicon Logic Camouflage) với các tiếp giáp P-N giả và dummy vias để vô hiệu hóa cả SEM die tracing lẫn EDA parsing.
```

```
[████████████████████] 100% [MISSION_ACCOMPLISHED]
```
