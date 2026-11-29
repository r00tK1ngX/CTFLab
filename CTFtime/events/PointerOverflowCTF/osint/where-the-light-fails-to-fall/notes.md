# 🎯 CHALLENGE RECON: WHERE THE LIGHT FAILS TO FALL

- **Event:** Pointer Overflow CTF 2026 (UW-Stevens Point)
- **Challenge URL:** https://pointeroverflowctf.com/challenges/where-light-falls/
- **Category:** Open-Source Intelligence (OSINT 400 - Wave 1)
- **Target Status:** [SOLVED & SUBMITTED]
- **Operator:** r00tK1ngX_VN (Team: DTU_CTF)

---

## 🔍 1. Challenge Overview & Clues
This summer I had an opportunity to go travelling. I took my pet pigeon, Sir Marcus Skuttlebanks, as well. I was sure to get a picture of him in literally every major city we visited. Can YOU determine which city I was in based only on the clues I've given you?

- **Observation Timestamp:** `2026-06-15 · 18:20 · UTC+03:00` (15:20:00 UTC)
- **Photo Artifact:** Photograph looking down at a pigeon on grey paving stones. A red arrow line indicates True North.

---

## 🔬 2. Methodology & Chronolocation Analysis
1. **Solar Ephemeris Calculation:**
   - On June 15, 2026 at 15:20 UTC, the sun is in the late afternoon for locations in UTC+03:00.
   - Solar declination is roughly $\delta \approx +23.33^\circ$.
2. **Shadow Vector vs True North:**
   - The red line indicates True North with slope $y = 0.4151x + 2879$, pointing towards the top-left (-157.46°).
   - Shadows from the pigeon and small sticks on the cobblestones point roughly East-Southeast (towards azimuth ~100° to 110°).
   - Evaluating solar elevation and azimuth across major cities in the UTC+03:00 timezone (Eastern Europe, Middle East, East Africa) identified **Beirut** (Lebanon, coordinates 33.8938° N, 35.5018° E).

---

## 🛠️ 3. Solved & Loot
- **Answer (City):** `Beirut`
- **Flag:** `POCTF{99.326.U4ZP7G44ORSI6FJB.H77T6X4NU2GWZ52TUWVWIOXICT}`
- **Server Confirmation:** `{"correct": true, "message": "Correct."}`
