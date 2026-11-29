# 📝 RECON NOTES: prince_walk (REVERSE ENGINEERING)
- **Target File:** prince_walk (ELF 64-bit stripped)
- **Challenge ID:** 46 (50 points, Reverse Engineering)
- **Mechanism:** Terminal sandbox for PINCE Int32 memory-editing practice
- **Target Coordinates:** (999999, 999999) [0xf423f, 0xf423f]
- **Key Function:** 0x2c52 checks (X == 999999 && Y == 999999) and executes 8320-round FNV/state derivation
- **Captured Flag:** CSSCTF{P12INC3_0R_P1NC3?}
