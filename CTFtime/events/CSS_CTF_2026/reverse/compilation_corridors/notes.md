# 📝 RECON NOTES: compilation_corridors (REVERSE)
- **Target File:** `src/challenge`
- **Format:** ELF 64-bit LSB pie executable, x86-64, not stripped
- **Platform:** CTFd (Challenge ID: 15 - [DEMO] Compilation corridors)
- **Description:** "Our secrets are safe in the binary..."
- **Triage & Analysis:**
  - `checksec` / `file` reveals an unstripped 64-bit ELF binary.
  - Section `.rodata` contains the hardcoded string literal `Flag: css{EverythingsOpensourceIfYouKnowAssembly}` at offset `0x20a0`.
  - Running `strings src/challenge | grep -i css` immediately reveals the flag without executing or debugging the binary.
- **Flag Captured:** `css{EverythingsOpensourceIfYouKnowAssembly}`
