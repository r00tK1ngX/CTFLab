# 📝 RECON NOTES: Chrono I (CRYPTOGRAPHY)
- **Challenge ID:** 20 (Cryptography - 69 pts - Beginner)
- **Description:** 
  `2026/09/21 14:35:07 - "As always, The time is always the key to unlock it"`
  Ciphertext: `ESUITO{gwfvb_xejqnf_nimgt_b_whhrlv}`
- **Cryptanalysis:**
  - Known plaintext header: `CSSCTF{`
  - Evaluating shifts modulo 26 between ciphertext and plaintext:
    `E -> C` (shift 2), `S -> S` (shift 0), `U -> S` (shift 2), `I -> C` (shift 6), `T -> T` (shift 0), `O -> F` (shift 9).
  - Sequence of shifts corresponds exactly to the timestamp digits: `20260921143507`.
  - Non-alphabetic characters do not consume digits of the key.
  - Decrypting the full ciphertext yields: `CSSCTF{every_second_hides_a_secret}`.
- **Flag Captured:** `CSSCTF{every_second_hides_a_secret}`
- **Submission Status:** Correct (+69 pts)
