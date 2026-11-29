# OverTheWire Bandit: Level 32 → Level 33

## Thông Tin Mục Tiêu (Challenge Information)
* **Máy chủ (Host):** `bandit.labs.overthewire.org`
* **Cổng (Port):** `2220`
* **Tài khoản (User):** `bandit32`
* **Mật khẩu (Password):** `pWuj5jBQ6IgV0NXwiH6g1pXRF8S1YvbT`
* **Mục tiêu (Objective):** Thoát khỏi môi trường vỏ bọc dòng lệnh bị giới hạn (`uppershell` - Uppercase Shell Jail) để giành quyền điều khiển một shell tiêu chuẩn, sau đó đọc mật khẩu của `bandit33` tại `/etc/bandit_pass/bandit33`.

---

## Ý Tưởng Cốt Lõi & Tư Duy Phá Án (The Detective Mindset)

### 1. Hiện trường vụ án: Chiếc lồng chữ in hoa (Restricted Shell)
Khi đăng nhập thành công qua giao thức SSH vào `bandit32`, hệ thống không đưa ta vào môi trường `bash` quen thuộc mà chào đón bằng một giao diện đặc biệt:
```text
WELCOME TO THE UPPERCASE SHELL
>> ls
sh: 1: LS: Permission denied
>> whoami
sh: 1: WHOAMI: Permission denied
>> id
sh: 1: ID: Permission denied
```

### 2. Hai manh mối quan trọng dẫn đường:
1. **Dấu vết rò rỉ `sh: 1: LS: ...`:** 
   * Tiền tố `sh: 1:` tiết lộ bí mật mấu chốt: `uppershell` không tự thực thi lệnh, mà nó đang âm thầm gọi một shell tiêu chuẩn là **`/bin/sh`** để thực thi câu lệnh của người dùng!
2. **Quy luật biến đổi của bộ lọc:**
   * Bộ lọc chỉ ép các ký tự chữ cái thường `a-z` thành chữ in hoa `A-Z`.
   * **Các ký tự đặc biệt (`$`, `/`, `.`, `;`) và chữ số (`0-9`) hoàn toàn KHÔNG BỊ BIẾN ĐỔI!**

---

## Deep Dive: Khái Niệm Nền Tảng (Core Technical Concepts)

Để hiểu tại sao chuỗi khai thác lại thành công, ta cần nắm vững 4 khái niệm nền tảng của hệ điều hành Linux:

### 1. Shell là gì? Sự khác nhau giữa `sh` và `/bin/bash`
- **Khái niệm Shell:** Trong Linux, người dùng không thể nói chuyện trực tiếp với Kernel (Nhân hệ điều hành). **Shell** đóng vai trò là "người phiên dịch dòng lệnh" (Command Line Interpreter) đứng ở giữa, nhận ký tự từ bàn phím, dịch thành lời gọi hệ thống cho Kernel thực thi.
- **`sh` (Bourne Shell):** Ra đời từ năm 1979, là shell nguyên bản, tối giản, tiêu chuẩn trên các hệ thống Unix/Linux (tuân theo chuẩn POSIX). Trên hầu hết các bản phân phối hiện đại, `/bin/sh` là symlink trỏ về `dash` hoặc chạy `bash` ở chế độ tương thích tối giản để tốc độ khởi động nhanh nhất.
- **`/bin/bash` (Bourne Again Shell):** Ra đời năm 1989, là bản nâng cấp toàn diện và là shell mặc định của người dùng trên Linux. Nó hỗ trợ lịch sử lệnh (`history`), tự động hoàn thành bằng phím `Tab`, màu sắc, mảng và các cấu trúc lập trình phức tạp.

### 2. Biến vị trí (Positional Parameters) `$0`, `$1`, `$2` là gì?
Khi bất kỳ một lệnh hoặc tệp kịch bản (script) nào được kích hoạt trong Linux, Shell sẽ chia nhỏ câu lệnh thành các tham số và tự động gán vào các biến vị trí:
```text
       $0             $1        $2         $3
   [Tên lệnh]      [Tham số 1] [Tham số 2] [Tham số 3]
```
- **`$0`**: Luôn luôn là **tên của chính chương trình hoặc shell đang thực thi câu lệnh đó** (tương ứng với `argv[0]` trong ngôn ngữ C).
  - Nếu bạn đang ở trong `bash`, `$0` chứa giá trị `bash` (hoặc `-bash`).
  - Nếu bạn đang ở trong `sh`, `$0` chứa giá trị `sh` (hoặc `/bin/sh`).
- **`$1`, `$2`, ...**: Các đối số truyền vào tiếp theo.

### 3. Giải phẫu mã nguồn C của `uppershell`
Khi truy cập `bandit32`, file cấu hình `/etc/passwd` chỉ định shell đăng nhập của ta là `/home/bandit32/uppershell`. Mã nguồn C thực tế của chương trình này hoạt động như sau:

```c
#include <stdio.h>   // Thư viện I/O: printf, fgets, stdin
#include <stdlib.h>  // Thư viện hệ thống: chứa hàm system()
#include <ctype.h>   // Thư viện xử lý ký tự: chứa hàm toupper()

int main() {
    char command[1024];
    printf("WELCOME TO THE UPPERCASE SHELL\n");

    while (1) {
        printf(">> ");
        fflush(stdout);
        
        // 1. Đọc chuỗi người dùng nhập vào bàn phím
        if (!fgets(command, sizeof(command), stdin)) break;
        
        // 2. Chuyển đổi mọi ký tự thành chữ in hoa bằng toupper()
        for (int i = 0; command[i]; i++) {
            command[i] = toupper(command[i]);
        }
        
        // 3. Thực thi chuỗi lệnh thông qua hàm system()
        system(command);
    }
    return 0;
}
```

### 4. Hai "tử huyệt" bảo mật của `uppershell`
1. **Lỗ hổng lọc dữ liệu hời hợt (Incomplete Sanitization - Flawed Blacklist):**
   - Hàm `toupper(c)` trong C chỉ kiểm tra các ký tự nằm trong bảng chữ cái `a-z` để đổi thành `A-Z`.
   - Các ký tự đặc biệt của Shell (`$`, `0-9`, `/`, `-`) không thuộc `a-z`, nên hoàn toàn đi qua bộ lọc mà không hề suy suyển!
2. **Lạm dụng hàm `system()` (Command Injection via Shell Interpreter):**
   - Hàm `system(cmd)` trong thư viện C chuẩn **không trực tiếp chạy file thực thi nhị phân**. Theo đặc tả chuẩn POSIX, hàm này thực chất âm thầm gọi một shell con:
     ```c
     execl("/bin/sh", "sh", "-c", command, (char *) 0);
     ```
   - Điều này đồng nghĩa: `system()` đã chuyển giao toàn bộ quyền phân tích cú pháp (Parameter Expansion, Wildcard, Subshell) cho `/bin/sh`.

---

## Chuỗi Phản Ứng Dây Chuyền Khi Bạn Gõ `$0` (The Chain Reaction)

Dưới đây là từng bước biến đổi dữ liệu diễn ra bên trong hệ thống khi ta gõ đúng 2 ký tự: `$0`:

```text
[BƯỚC 1]: Bạn gõ: "$0" vào bàn phím
                    │
                    ▼
[BƯỚC 2]: uppershell duyệt vòng lặp toupper():
          - Ký tự '$' không phải chữ cái ──> Giữ nguyên '$'
          - Ký tự '0' không phải chữ cái ──> Giữ nguyên '0'
          (Chuỗi lệnh vẫn nguyên vẹn: "$0")
                    │
                    ▼
[BƯỚC 3]: uppershell gọi hàm: system("$0")
                    │
                    ▼
[BƯỚC 4]: Hàm system() khởi động tiến trình con:
          /bin/sh -c "$0"
                    │
                    ▼
[BƯỚC 5]: Tiến trình /bin/sh mở rộng biến (Parameter Expansion):
          - Biến $0 trong /bin/sh luôn là tên của chính nó: "sh"
          - Chuỗi "$0" được thay thế bằng chuỗi: "sh"
                    │
                    ▼
[BƯỚC 6]: /bin/sh thực thi lệnh: "sh"
          - Khi lệnh sh được chạy mà KHÔNG có tham số (-c hay file script),
            nó tự động mở ra một phiên DÒNG LỆNH TƯƠNG TÁC (Interactive Shell) mới!
                    │
                    ▼
[KẾT QUẢ]: Con trỏ chuyển từ ">> " sang "$ " ──> THOÁT NGỤC THÀNH CÔNG!
```

---

## Cơ Chế Leo Thang Đặc Quyền (Privilege Escalation via SUID)

Sau khi thoát khỏi lồng chữ hoa ra shell `$ `, tại sao ta lại đọc được mật khẩu của `bandit33`?

Khi kiểm tra thuộc tính tệp `uppershell`:
```bash
ls -la uppershell
```
Kết quả hiển thị:
```text
-rwsr-x--- 1 bandit33 bandit32 15136 Jun 24 14:59 uppershell
```
* **Cờ SUID (`s` - Set User ID):** Tệp nhị phân `uppershell` thuộc sở hữu của người dùng **`bandit33`** và nhóm `bandit32`. Cờ `s` có nghĩa là bất kỳ ai chạy chương trình này thì tiến trình sẽ mang quyền lực hiệu dụng (**Effective UID**) của chủ sở hữu tệp (`bandit33`).
* Khi ta dùng `$0` để sinh ra shell con `sh`, tiến trình `sh` mới này được thừa hưởng toàn bộ quyền hạn `bandit33` từ tiến trình cha `uppershell`.
* Nhờ vậy, ta có toàn quyền đọc tệp mật khẩu tại `/etc/bandit_pass/bandit33`!

---

## Step-by-Step Solution: Các Bước Thực Hiện Chi Tiết

### Bước 1: Đăng nhập vào Bandit 32 qua SSH
Kết nối tới máy chủ Bandit cổng `2220`:
```bash
ssh bandit32@bandit.labs.overthewire.org -p 2220
```
Nhập mật khẩu của `bandit32`:
```text
pWuj5jBQ6IgV0NXwiH6g1pXRF8S1YvbT
```

### Bước 2: Phá vỡ chiếc lồng in hoa bằng biến `$0`
Khi màn hình xuất hiện lời chào và dấu nhắc lệnh `>> `, gõ:
```text
$0
```
Nhấn **Enter**. Giao diện lập tức đổi thành con trỏ shell chuẩn:
```text
$ 
```

### Bước 3: Xác minh quyền hạn và lấy cờ (Flag)
Kiểm tra danh tính hiện tại:
```bash
$ id
uid=11032(bandit32) gid=11032(bandit32) euid=11033(bandit33) groups=11032(bandit32)
```
*Chú ý: `euid=11033(bandit33)` xác nhận ta đang sở hữu quyền hạn thực thi của `bandit33`.*

Đọc file mật khẩu của màn tiếp theo:
```bash
$ cat /etc/bandit_pass/bandit33
```
Kết quả trả về mật khẩu:
```text
u4P2CyPOwPGLe94RdD9Uo2FxFwvnFswM
```

---

## Common Pitfalls: Những Vấp Ngã Thực Tế & Cách Xử Lý

| STT | Tình huống / Lỗi gặp phải | Nguyên nhân gốc rễ | Cách nhận biết & Khắc phục |
| :---: | :--- | :--- | :--- |
| **1** | Cố gắng gõ các lệnh thông thường (`ls`, `whoami`, `cat`) | Tất cả chữ cái đều bị `toupper()` ép thành chữ IN HOA (`LS`, `WHOAMI`, `CAT`). Linux là hệ điều hành phân biệt hoa/thường nên báo lỗi lệnh không tồn tại. | Tuyệt đối không nhập chữ cái thường trực tiếp. Phải sử dụng ký tự đặc biệt hoặc biến môi trường không bị biến đổi. |
| **2** | Thử tải `uppershell` về máy cá nhân bằng lệnh `scp` bị lỗi: `Received message too long` | Chương trình `uppershell` tự in dòng `WELCOME TO THE UPPERCASE SHELL` ngay khi phiên SSH mở ra. Giao thức `scp` truyền dữ liệu nhị phân nên các dòng chữ text này làm hỏng gói tin bắt tay. | Không dùng `scp`. Thay vào đó, sau khi thoát ra shell `$`, dùng lệnh `base64 uppershell` rồi copy chuỗi text về máy nếu muốn dịch ngược binary. |
| **3** | Lúng túng khi thấy prompt chuyển từ `>> ` sang `$ ` | Tưởng rằng hệ thống vẫn bị kẹt trong `uppershell`. Dấu `$` chính là ký hiệu con trỏ mặc định của `/bin/sh` tiêu chuẩn. | Thấy dấu `$` có nghĩa là đã bẻ khóa thành công; có thể gõ các lệnh Linux bình thường (`ls`, `id`, `cat`). |
| **4** | Tại sao không dùng `$SHELL`? | Nếu biến môi trường `$SHELL` được định nghĩa là `/bin/bash` hay `/bin/sh`, gõ `$SHELL` cũng sẽ thoát ngục được. Tuy nhiên, `$SHELL` có thể bị quản trị viên xóa rỗng trước khi login, trong khi `$0` là biến vị trí nội tại của Shell luôn luôn tồn tại. | `$0` luôn là phương án thoát hiểm đáng tin cậy và ổn định nhất. |

---

## Bài Học & Kinh Nghiệm Rút Ra (Takeaways & Secure Coding)

### 1. Kiến thức cốt lõi về Hệ thống Linux
- **Cơ chế Parameter Expansion của Shell:** Shell xử lý và thay thế biến trước khi thực thi câu lệnh. Tận dụng các biến nội tại như `$0` là kỹ thuật hàng đầu trong việc phá vỡ các môi trường giới hạn (Escape Restricted Shell / Jailbreak).
- **Hàm `system()` là con dao hai lưỡi:** `system()` luôn sinh ra một subshell `/bin/sh`. Bất kỳ chuỗi đầu vào nào không được kiểm soát chặt chẽ khi đưa vào `system()` đều dẫn tới lỗi thực thi mã từ xa (Command Injection).

### 2. Tư duy Lập trình An toàn (Secure Coding)
- **Không bao giờ dùng cơ chế Blacklist (Chặn những gì nghĩ là xấu):**
  - Tác giả đoạn code nghĩ rằng: *"Chỉ cần biến chữ thường thành chữ hoa là ngăn chặn được lệnh Linux"*. Đây là tư duy Blacklist sai lầm kinh điển, vì hacker luôn tìm ra các ký tự nằm ngoài danh sách bị chặn (như `$`, `0-9`, `/`, `;`).
- **Luôn luôn sử dụng Whitelist (Chỉ cho phép những gì được định nghĩa trước):**
  - So sánh chính xác chuỗi người dùng nhập với danh sách lệnh cho phép (ví dụ: chỉ chấp nhận `"HELP"`, `"EXIT"`, ngoài ra từ chối tất cả).
- **Thay thế `system()` bằng họ hàm `exec` (`execve` / `posix_spawn`):**
  - Các hàm này thực thi trực tiếp file nhị phân mà **không thông qua trình thông dịch Shell**, khiến các ký tự đặc biệt như `$0`, `;`, `|` trở nên hoàn toàn vô hại.

---

## Final Result (Kết Quả Cuối Cùng)
* **Next Level User:** `bandit33`
* **Next Level Password:** `u4P2CyPOwPGLe94RdD9Uo2FxFwvnFswM`
