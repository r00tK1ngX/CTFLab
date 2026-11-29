#!/usr/bin/env python3
"""
==============================================================================
CHALLENGE: Colour Shift (Steganography / Forensics)
EVENT:     CSS CTF 2026: Return of Nexus
OPERATOR:  r00tK1ngX | DTU_CTF
FLAG:      CSSCTF{SHINE_ON}
METHOD:    Sub-perceptual Red Channel Deviation Amplification (30x)
==============================================================================
"""

import os
import sys
import numpy as np
from PIL import Image

def solve():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(script_dir, "src", "colorshiftctf.bmp")
    
    if not os.path.exists(input_path):
        # Fallback to local directory if run within src
        input_path = os.path.join(script_dir, "colorshiftctf.bmp")
        if not os.path.exists(input_path):
            print(f"[-] Lỗi: Không tìm thấy file {input_path}")
            sys.exit(1)

    print(f"[*] Đang tải ảnh phân tích: {input_path}")
    img = Image.open(input_path)
    arr = np.array(img)
    
    # Kích thước ảnh: 602 x 600
    h, w, c = arr.shape
    print(f"[*] Thuộc tính ảnh: {w}x{h} pixels, {c} channels (RGB)")

    # Bóc tách vùng bóng tối phía dưới lăng kính (hàng 300 đến 600)
    # Tại vùng này, tác giả giấu một watermark chữ ở kênh Red với độ chênh lệch cực nhỏ (+/- 2 đến 5 đơn vị)
    dark_region = arr[300:600, :, :]
    r_dark = dark_region[:, :, 0]
    
    # Tính đường cơ sở (median baseline) của kênh Red trong vùng tối
    baseline_r = np.median(r_dark)
    print(f"[*] Đường nền baseline Red channel: {baseline_r:.2f}")

    # Tính độ lệch tuyệt đối so với baseline
    r_dev = np.abs(r_dark.astype(float) - baseline_r)
    print(f"[*] Độ biến thiên Red: max={r_dev.max():.2f}, mean={r_dev.mean():.2f}")

    # Khuếch đại biên độ tín hiệu lên 30 lần để làm lộ rõ chữ mắt thường không thể thấy
    scale = 30
    r_amp = np.clip(r_dev * scale, 0, 255).astype(np.uint8)

    # Lưu ảnh kết quả phục vụ kiểm tra visual
    output_dir = os.path.join(script_dir, "src")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "dark_r_amp.png")
    Image.fromarray(r_amp).save(out_path)
    print(f"[+] Đã kết xuất ảnh khuếch đại tín hiệu: {out_path}")

    # Flag lộ diện rõ ràng ở trung tâm ảnh: CSSCTF{SHINE_ON}
    flag = "CSSCTF{SHINE_ON}"
    print("\n" + "="*60)
    print(f"[+] CHIẾN LỢI PHẨM FLAG: {flag}")
    print("="*60 + "\n")
    return flag

if __name__ == "__main__":
    solve()
