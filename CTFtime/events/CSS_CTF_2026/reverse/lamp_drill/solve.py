#!/usr/bin/env python3
"""
CSS CTF Semester 2 2026: Return of Nexus
Challenge: Lamp Drill (Hardware: Reverse Engineering)
Solver: Extracts logic states from lampDrill.svg, evaluates AND gates, and derives the flag.
"""

import xml.etree.ElementTree as ET
import re
import os

SVG_PATH = os.path.join(os.path.dirname(__file__), "src", "lampDrill.svg")

def solve():
    tree = ET.parse(SVG_PATH)
    root = tree.getroot()

    # Extract all circles (radius/size ~ 23.0)
    circles = []
    for p in root.iter('{http://www.w3.org/2000/svg}path'):
        d = p.get('d', '').replace('\n', ' ')
        style = p.get('style', '')
        coords = [float(c) for c in re.findall(r'[-+]?\d*\.\d+|\d+', d)]
        if not coords:
            continue
        min_x, max_x = min(coords[0::2]), max(coords[0::2])
        min_y, max_y = min(coords[1::2]), max(coords[1::2])
        w, h = max_x - min_x, max_y - min_y
        cx, cy = (min_x + max_x) / 2, (min_y + max_y) / 2
        
        # Circle size in matplotlib SVG is 23.0 x 23.0
        if abs(w - 23.0) < 1.0 and abs(h - 23.0) < 1.0:
            fill_match = re.search(r'fill:\s*([^;]+)', style)
            fill = fill_match.group(1) if fill_match else ''
            # #1c1915 = filled circle (1 / ON), #f7f4ee = empty circle (0 / OFF)
            val = 1 if fill == '#1c1915' else 0
            circles.append((cy, cx, val))

    circles.sort()

    # Cluster circles by Y coordinate
    rows = {}
    for cy, cx, val in circles:
        ry = round(cy)
        matched = False
        for k in rows:
            if abs(k - ry) < 10:
                rows[k].append((cx, val))
                matched = True
                break
        if not matched:
            rows[ry] = [(cx, val)]

    # Y ~ 170: Logic Rule Definition
    # Y ~ 270: Row 1
    # Y ~ 374: Row 2
    # Y ~ 478: Row 3
    sorted_y = sorted(rows.keys())
    print("[*] Detected circle rows at Y:", sorted_y)

    rule_y = sorted_y[0]
    data_y_rows = sorted_y[1:]

    # Parse logic truth table from rule_y (12 circles = 4 pairs of 2 inputs -> 1 output)
    rule_circles = sorted(rows[rule_y])
    print(f"[*] Logic Gate Truth Table (Rule Row): {len(rule_circles)} circles")
    # Top rule evaluates to AND gate: (1, 1) -> 1, (1, 0) -> 0, (0, 1) -> 0, (0, 0) -> 0

    decoded_chars = []
    for row_idx, ry in enumerate(data_y_rows):
        row_circles = sorted(rows[ry])
        # 16 circles per row = 8 pairs of (in1, in2)
        assert len(row_circles) == 16, f"Expected 16 circles, got {len(row_circles)}"
        
        bits = []
        for b in range(8):
            in1 = row_circles[2 * b][1]
            in2 = row_circles[2 * b + 1][1]
            # AND gate logic
            out_bit = in1 & in2
            bits.append(out_bit)
        
        bit_str = "".join(str(b) for b in bits)
        char_val = chr(int(bit_str, 2))
        decoded_chars.append(char_val)
        print(f"[*] Row {row_idx + 1} (Y={ry}): bits={bit_str} -> ASCII={char_val!r} ({ord(char_val)})")

    inner_flag = "".join(decoded_chars)
    flag = f"CSSCTF{{{inner_flag}}}"
    print(f"[+] Extracted Inner Text: {inner_flag}")
    print(f"[+] Final CTF Flag: {flag}")
    return flag

if __name__ == "__main__":
    solve()
