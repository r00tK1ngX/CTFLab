# 📝 RECON NOTES: chrono_ii (CRYPTOGRAPHY)
- **Target URL:** `http://34.116.80.78:8001`
- **Category:** Cryptography
- **Platform:** CSS CTF Semester 2 2026: Return of Nexus (Challenge ID: 21)
- **Points:** 300 (Intermediate / High Value)
- **Description:**
  > "We have again intercepted their talk and the cipher text, but this time it seems like its always changing. Help us!
  > \"The Time is ticking, it will never stop, no one will ever decrypt it\"
  > Flag Format: CSSCTF{...}"
- **Triage & Analysis:**
  1. Web application broadcasts an encrypted flag updating every second at 1 Hz via `/api/feed` and `/capture.json`.
  2. The prompt and page note:
     > "Gears are beautiful. A few turning together can tell the time. — a note left inside the mechanism"
  3. Known Plaintext Attack (KPA) on the prefix `CSSCTF`:
     - Calculating $(c_i - p_i) \pmod{26}$ across the 60 captured records revealed exact time-lagged repeats.
     - Lags between columns:
       - $lag(pos\ 0, pos\ 2) = -9$
       - $lag(pos\ 0, pos\ 4) = -18$
       - $lag(pos\ 0, pos\ 3) = 25$
       - $lag(pos\ 0, pos\ 1) = 34$
     - This demonstrates a 2D rotating gear mechanism:
       $$K(ki, t) = F((t - 34 \times ki) \pmod{77})$$
       where $P = 77 = 7 \times 11$ represents two interlocking clockwork gears.
  4. Decryption Scheme:
     - Non-alphanumeric punctuation (`{`, `}`, `_`) are preserved verbatim and do NOT advance the key index $ki$.
     - Alphanumeric characters advance $ki$ by 1:
       - Uppercase: $(c - 'A' - K) \pmod{26} + 'A'$
       - Lowercase: $(c - 'a' - K) \pmod{26} + 'a'$
       - Digits: $(d - K) \pmod{10}$
  5. Applying the 77-state gear map across any record yields the plaintext flag:
     `CSSCTF{th3_cl0ck_r3m3mb3rs_3very_s3c0nd}`.
- **Flag Captured:** `CSSCTF{th3_cl0ck_r3m3mb3rs_3very_s3c0nd}` (Status: Correct / Verified on live CTFd scoreboard)
