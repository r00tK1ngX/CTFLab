# 📝 RECON NOTES: lamp_drill (HARDWARE: REVERSE ENGINEERING)
- **Target Files:** `src/lampDrill.png`, `src/lampDrill.svg`
- **Category:** Hardware: Reverse Engineering
- **Platform:** CSS CTF Semester 2 2026: Return of Nexus (Challenge ID: 35)
- **Points:** 49
- **Description:** "Warm-up. No spaces."
- **Hints:**
  1. "These artists may help"
  2. "Logical"
- **Triage & Analysis:**
  - The challenge provides an image/SVG depicting logic gates represented as lamp states (circles).
  - Filled circle (`●` / `#1c1915`) = 1 / HIGH / ON.
  - Empty circle (`○` / `#f7f4ee`) = 0 / LOW / OFF.
  - Top header defines the logic truth table:
    - `1 1 -> 1`
    - `1 0 -> 0`
    - `0 1 -> 0`
    - `0 0 -> 0`
    - This is the standard boolean AND logic gate (`out = in1 & in2`).
  - Below the divider, there are 3 rows of 8 boxes (8 pairs of inputs = 8 bits = 1 ASCII byte per row):
    - Row 1: `(1,0), (1,1), (1,1), (0,1), (0,0), (1,0), (1,1), (1,1)` -> AND evaluates to `01100011` = 0x63 = `'c'`
    - Row 2: `(0,1), (1,1), (1,1), (1,1), (1,0), (0,1), (1,1), (1,1)` -> AND evaluates to `01110011` = 0x73 = `'s'`
    - Row 3: `(0,0), (1,1), (1,1), (1,1), (1,0), (0,1), (1,1), (1,1)` -> AND evaluates to `01110011` = 0x73 = `'s'`
  - Concatenating the decoded characters yields `css`.
  - Wrapping in official tournament flag format `CSSCTF{...}` gives `CSSCTF{css}`.
  - The hint "These artists may help" refers to the Brazilian rock/dance band CSS ("Cansei de Ser Sexy"), confirming the 3-letter acronym.
- **Flag Captured:** `CSSCTF{css}` (Status: Correct / Verified on platform)
