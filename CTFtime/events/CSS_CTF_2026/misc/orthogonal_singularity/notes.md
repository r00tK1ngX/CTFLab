# 📝 RECON NOTES & AUDIT: Orthogonal Singularity (MISC)

## 01. Challenge Profile
- **CTF Event:** CSS CTF 2026: Return of Nexus (ctf.cybersecurity.sydney)
- **Challenge ID:** 41 (600 Points, Category: Misc)
- **Target Host / Service:** `nc 34.116.80.78 7878`
- **Provided Attachments:** None (`FILES: []` on platform)
- **Flag Format:** `CSSCTF{...}`

---

## 02. Audited Epistemic Classification of Claims

### Layer Separation Matrix
```text
SEMANTIC OBJECT (Physical / Mathematical Entity)
       ↓
CANONICAL REPRESENTATION (Abstract Type / Units / Structure)
       ↓
BYTE SERIALIZATION (Byte Layout / Endianness / Struct / Encoding)
       ↓
HEX ENCODING (Hex String Transferred over Socket)
```
*Correction Note:* Failed serializations (`<HH`, `<II`, `<qq`, `<ff`, `<dd`) only invalidate specific `(Canonical Representation, Byte Serialization)` pairs, NOT the underlying Semantic Object.

### Claim Status Audit
- `32,000 bytes = 16,000 samples int16 LE`: **CONFIRMED** (Directly verified on raw burst bytes; continuous audio waveform centered at 0, signed int16 limits).
- `Sampling rate fs = 16,000 Hz, duration 1.0s`: **STRONG INFERENCE** (Directly stated as "16 kHz trajectory" in prompt; 16,000 samples @ 16 kHz = 1.0s).
- `Carrier model f(t) = f0 + (f1 - f0) t^2`: **CONFIRMED** (Hilbert cross-correlation achieves 99.999% of theoretical maximum; residual is pure white Gaussian noise: kurtosis -0.084, autocorrelation -0.015).
- `Carrier frequencies are exact multiples of 4 Hz`: **CONFIRMED** (Empirically verified across 15+ sessions: all f0, f1 are integers divisible by 4, ML estimate error < 0.05 Hz).
- `Server prompt is 'f_bounds [hex]> '`: **CONFIRMED** (Observed directly on socket stream).
- `Server calls bytes.fromhex() on input`: **STRONG INFERENCE** (Prompt specifies `[hex]`; non-hex characters like `,`, ` `, `Z` trigger immediate connection drop).
- `Server uses struct.unpack()`: **HYPOTHESIS** (Unverified; server could use string decode, numpy, int conversion, or slice parsing).
- `Server uses numpy.frombuffer()`: **HYPOTHESIS** (Unverified).
- `Server deployed via socat without stderr mapping`: **STRONG INFERENCE** (Standard CTFd container pattern; unhandled exceptions close TCP socket with 0 bytes).
- `f_bounds expects a 2-tuple of frequencies`: **HYPOTHESIS** (Unverified semantic model; "bounds" could be an ASCII range, time-frequency box, or derived descriptor).

---

## 03. Investigation of 4 Hz Frequency Grid

1. **Quantization / FFT Resolution (N = 4000 @ 16 kHz)**:
   - `fs / 4 = 4000` samples. Corresponds to 0.25s time window or 4000-bin DFT.
   - Status: **STRONG INFERENCE** (Generator likely uses discrete bin grid `k * 4`).
2. **Author Code Random Generator Step**:
   - `random.randrange(start, stop, 4)` or `k = random.randint(...); f = k * 4`.
   - Status: **HYPOTHESIS** (Standard CTF challenge pattern).
3. **Symbol Modulation Encoding**:
   - Frequencies encode ASCII/data symbols.
   - Status: **REJECTED** (Values across sessions do not correspond to meaningful ASCII or coherent messages; residual signal contains no secondary carrier or data constellation).

---

## 04. Competing Semantic Models for `f_bounds`

| Model | Semantic Meaning | Supporting Evidence | Contradictory Evidence | Confidence |
| :--- | :--- | :--- | :--- | :--- |
| **Model A: Endpoint Interval** | Frequency limits $[f_0, f_1]$ in Hz | Sweep is monotonic; $f(0)=f_0, f(1)=f_1$; prompt says "lock the frequency bounds" | Standard binary structs failed; in-session ASCII `f0:f1` hex failed | **40%** (Weakened) |
| **Model B: Start & Bandwidth** | $(f_0, \Delta f)$ where $\Delta f = f_1 - f_0$ | Radar/SDR chirp parameter convention | `<HH` and `<II` failed | **15%** |
| **Model C: Time-Frequency Box** | 4-tuple $[t_0, f_0, t_1, f_1]$ | Spectrogram bounding box in audio event detection | `<4f` and `<4I` failed | **10%** |
| **Model D: Discrete Bin Interval** | $[k_0, k_1]$ where $k = f / 4$ | Frequencies strictly divisible by 4 | `<HH`, `>HH`, `<II` failed | **20%** |
| **Model E: Trajectory Track** | Array of frequencies along trajectory | Prompt mentions "trajectory" | Prompt specifies "bounds", not "track" | **10%** |
| **Model F: Derived Token / Hash** | De-chirped hash or demodulated token | "extract core telemetry" | Residual has no signal (pure Gaussian noise); prompt says `f_bounds` | **< 5%** |
| **Model G: Alternative Delimited String** | Range string with comma or space | Standard Python / math range syntax | Space string and JSON list failed | **25%** |

---

## 05. Previous Live Experiment (Out-of-Session Baseline)

- **Payload**: `323734343a33393030` (`2744:3900`, Session 1 values)
- **Live Session**: $f_0 = 1624, f_1 = 5412$
- **Result**: Connection closed with 0B in 211.56 ms. Confounded by mismatched session values.

---

## 06. In-Session Controlled Live Experiment

SEMANTIC MODEL:
endpoint interval (f0, f1) — HYPOTHESIS

SESSION BINDING:
tested using CURRENT session values

REPRESENTATION:
ASCII "f0:f1" — TESTED IN-SESSION

SERIALIZATION:
ASCII bytes → hex — TESTED IN-SESSION

CURRENT SESSION (Session 30):
f0 = 1056
f1 = 5268

RESULT:
Connection rejected with EOF (0 bytes received) in 174.15 ms. No stage progression. No new challenge state. Current-session endpoint representation rejected.

---

## 07. Live Probe #1: Double-Hex Colon Model (Session 31)

- **Timestamp:** 2026-10-01T15:38:26Z
- **Hypothesis Under Test:** H2a (Double-Hex Colon Model: `f"{f0:x}:{f1:x}".encode().hex()`)
- **Objective:** Test whether `[hex]` prompt signifies hexadecimal string formatting inside outer hex transport.
- **Session Telemetry:**
  - PoW Prefix: `9bf9ef0155c52bb0ce2b2106`, Nonce: `80717076` (solved in 9.94s)
  - Raw Burst: 32,000 bytes (16,000 int16 LE samples @ 16 kHz)
  - Burst SHA256: `195854c93e3a7a590953e391b921515f1e153b4240d75b20adcc9fdb1d5cd3b4`
  - In-Session Fit: $f_0 = 1888$ Hz ($1888 \equiv 0 \pmod 8$), $f_1 = 4516$ Hz ($4516 \equiv 4 \pmod 8$)
  - Hilbert Correlation: $90584636.87$ ($> 99.999\%$ of theoretical max)
- **Candidate Text:** `760:11a4` ($1888 = 0\text{x}760, 4516 = 0\text{x}11a4$)
- **Wire Payload:** `3736303a31316134` (16 hex chars = 8 ASCII bytes)
- **Result:**
  - Server returned: 0 bytes (EOF)
  - Round-trip time: 168.24 ms
  - Stage progression: None (Connection terminated)
- **Elimination:**
  - Double-Hex Colon representation `f0_hex:f1_hex` is strictly ELIMINATED.

---

## 08. Live Probe #2: Fixed-Width Hex ASCII + Outer Hex (Session 32)

- **Timestamp:** 2026-10-01T15:40:53Z
- **Hypothesis Under Test:** Fixed-Width Hex ASCII + Outer Hex (`f"{f0:04x}{f1:04x}".encode().hex()`)
- **Objective:** Test un-delimited fixed-width 4-digit hexadecimal ASCII representation without delimiters.
- **Session Telemetry:**
  - PoW Prefix: `7de32d93dd22ec8dd9ad1568`, Nonce: `23070857` (solved in 2.53s)
  - Raw Burst: 32,000 bytes (16,000 int16 LE samples @ 16 kHz)
  - Burst SHA256: `5e7a7089f68d39056123cb6be887bd4546feecc554dbac1593ea2191a30bcded`
  - In-Session Fit: $f_0 = 2504$ Hz ($2504 \equiv 0 \pmod 8$, $313 \times 8$), $f_1 = 4604$ Hz ($4604 \equiv 4 \pmod 8$, $575 \times 8 + 4$)
  - Hilbert Correlation: $92155211.94$ ($> 99.999\%$ of theoretical max)
- **Candidate Text:** `"09c811fc"` ($2504 = 0\text{x}09c8, 4604 = 0\text{x}11fc$)
- **Raw ASCII Bytes:** `b"09c811fc"` (8 bytes)
- **Wire Hex Payload:** `"3039633831316663"` (16 hex chars)
- **Result:**
  - Server returned: 0 bytes (EOF)
  - Round-trip time: 163.00 ms
  - Stage 3 opened: NO (Connection closed by remote host)
- **Elimination:**
  - Fixed-width hex ASCII representation `f"{f0:04x}{f1:04x}".encode().hex()` is strictly ELIMINATED.
  - Field-boundary mechanism of un-delimited fixed-width hex ASCII is weakened.

---

## 09. Live Probe #3: Single Packed 32-Bit Scalar (Session 33)

- **Timestamp:** 2026-10-01T15:43:38Z
- **Hypothesis Under Test:** Single Packed 32-Bit Scalar $M_2 = (f_1 \ll 16) \mid f_0$ with Big-Endian byte packing (`struct.pack('>I', M2).hex()`)
- **Objective:** Exhaustively test the final untested permutation of 2 uint16s in a 4-byte packed scalar.
- **Session Telemetry:**
  - PoW Prefix: `d0392fdca3cbb9a1d5c909d5`, Nonce: `1556718` (solved in 0.16s)
  - Raw Burst: 32,000 bytes (16,000 int16 LE samples @ 16 kHz)
  - Burst SHA256: `1bea35c0072a24fbdf813f7bddf3958a7aba8edee2fef7c56d07d761fa81ef41`
  - In-Session Fit: $f_0 = 2576$ Hz ($2576 \equiv 0 \pmod 8$, $322 \times 8$), $f_1 = 5124$ Hz ($5124 \equiv 4 \pmod 8$, $640 \times 8 + 4$)
  - Hilbert Correlation: $92213545.01$ ($> 99.999\%$ of theoretical max)
- **Packed Numerical Value:** $335809040$ (`0x14040a10`)
- **Raw Bytes:** `b'\x14\x04\n\x10'` (4 bytes)
- **Wire Hex Payload:** `"14040a10"` (8 hex chars)
- **Result:**
  - Server returned: 0 bytes (EOF)
  - Round-trip time: 166.26 ms
  - Stage 3 opened: NO (Connection closed by remote host)
- **Elimination:**
  - Exact representation `struct.pack('>I', (f1 << 16) | f0).hex()` is strictly ELIMINATED.
  - ALL FOUR standard 4-byte uint16/uint32 binary packing permutations (`<HH(f0,f1)`, `>HH(f0,f1)`, `<HH(f1,f0)`, `>HH(f1,f0)`) are now CONFIRMED EXCLUDED.
- **Investigation Budget:** Controlled live investigation extended for urgent 256-state cyclic channel register hypothesis.

---

## 10. Live Probe #4: 256-State Cyclic Channel Register Model (Session 34)

- **Timestamp:** 2026-10-02T01:06:23+07:00
- **Hypothesis Under Test:** 256-State Cyclic Channel Register Model
  - `initial_state = (f0 // 8) & 0xff`
  - `terminal_state = ((f1 - 4) // 8) & 0xff`
  - Wire Hex: `bytes([terminal_state, initial_state]).hex()` (4 hex characters = 2 bytes)
- **Objective:** Test whether the 8-Hz quantization maps to an 8-bit cyclic state space and serializes as a standard 2-byte network register `[terminal, initial]` in Big-Endian order.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - PoW Prefix: `bf41d2293caacf8bf84b85db`, Nonce: `8348092` (solved in 0.18s)
  - In-Session Fit: $f_0 = 1760$ Hz ($1760 \equiv 0 \pmod 8$, $220 \times 8$), $f_1 = 4844$ Hz ($4844 \equiv 4 \pmod 8$, $605 \times 8 + 4$)
  - Hilbert Correlation: $92423375.85$ ($> 99.999\%$ of theoretical max)
  - `initial_index` = $220$, `terminal_index` = $605$
  - `initial_state` = $220$ (`0xdc`), `terminal_state` = $605 \pmod{256} = 93$ (`0x5d`)
- **Raw Bytes:** `b']\xdc'` (`[0x5d, 0xdc]`, 2 bytes)
- **Wire Hex Payload:** `"5ddc"` (4 hex characters)
- **Result:**
  - Server returned: 0 bytes (EOF)
  - Round-trip time: 175.88 ms
  - Stage 3 opened: NO (Connection closed by remote host)
- **Elimination:**
  - Exact representation `bytes([( (f1-4)//8 ) & 0xff, (f0//8) & 0xff]).hex()` is strictly ELIMINATED.
  - The direct modulo-256 cyclic channel state hypothesis is REJECTED for this serialization.

---

## 11. Live Probe #5: Big-Endian uint16 Delta Register Model (Session 35)

- **Timestamp:** 2026-10-02T01:17:02+07:00
- **Hypothesis Under Test:** Big-Endian uint16 Frequency Delta Register `struct.pack(">H", f1 - f0).hex()`
- **Objective:** Exhaustively test whether the "two-byte network register" represents the frequency deviation $\Delta f$ in standard network byte order (Big-Endian uint16).
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - PoW Prefix: `73bc32576182cdc98aeccff5`, Nonce: `42585899` (solved in 4.92s)
  - Raw Burst: 32,000 bytes (16,000 int16 LE samples @ 16 kHz)
  - Burst SHA256: `e14c45edb659257d803dcff03bc19884321386a4a1a97e8b97d89f61e9b7a6cd`
  - In-Session Fit: $f_0 = 1288$ Hz ($1288 \equiv 0 \pmod 8$, $161 \times 8$), $f_1 = 4684$ Hz ($4684 \equiv 4 \pmod 8$, $585 \times 8 + 4$)
  - Hilbert Correlation: $91909800.87$ ($> 99.999\%$ of theoretical max)
  - Frequency Delta: $\Delta f = 4684 - 1288 = 3396$
  - Numerical Value: $3396$ (`0x0d44`)
  - Raw Bytes: `b'\rD'` (`[0x0d, 0x44]`, 2 bytes)
  - Wire Hex Payload: `"0d44"` (4 hex characters)
- **Result:**
  - Server returned: 0 bytes (EOF)
  - Round-trip time: 184.30 ms
  - Stage 3 opened: NO (Connection closed by remote host)
- **Elimination:**
  - Big-Endian uint16 frequency difference `struct.pack(">H", f1 - f0).hex()` is strictly ELIMINATED.
  - Frequency delta $\Delta f$ in both Little-Endian (`<H`) and Big-Endian (`>H`) is now experimentally rejected.

---

## 12. Live Probe #6: Fixed Base 800/3604 Channel State Model (Session 36)

- **Timestamp:** 2026-10-02T01:34:14+07:00
- **Hypothesis Under Test:** Fixed Physical Band Origin Model
  - $\text{BASE}_0 = 800\text{ Hz}$, $\text{BASE}_1 = 3604\text{ Hz}$
  - `initial_state = (f0 - 800) // 8`
  - `terminal_state = (f1 - 3604) // 8`
  - Wire Hex: `bytes([terminal_state, initial_state]).hex()` (4 hex characters)
- **Objective:** Controlled test of whether band origins are anchored at $800\text{ Hz}$ and $3604\text{ Hz}$ to form 8-bit channel state indices.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - PoW Prefix: `d03bd147e70ed6f5b6a7cc7b`, Nonce: `2126995` (solved in 0.30s)
  - In-Session Fit: $f_0 = 2152\text{ Hz}$ ($2152 \equiv 0 \pmod 8$), $f_1 = 5244\text{ Hz}$ ($5244 \equiv 4 \pmod 8$)
  - Hilbert Correlation: $92112237.84$ ($> 99.999\%$ of theoretical max)
  - `initial_state` = $(2152 - 800) // 8 = 169$ (`0xa9`)
  - `terminal_state` = $(5244 - 3604) // 8 = 205$ (`0xcd`)
- **Raw Bytes:** `b'\xcd\xa9'` (`[0xcd, 0xa9]`, 2 bytes)
- **Wire Hex Payload:** `"cda9"` (4 hex characters)
- **Result:**
  - Server returned: 0 bytes (EOF)
  - Round-trip time: 183.46 ms
  - Stage 3 opened: NO (Connection closed by remote host)
- **Elimination:**
  - The exact fixed-origin hypothesis $\text{BASE}_0=800, \text{BASE}_1=3604$ with big-endian byte order `[terminal, initial]` is strictly ELIMINATED.

---

## 13. Live Exhaustive Affine Sweep: Phase Lock Confirmed (Session 37)

- **Timestamp:** 2026-10-02T01:47:32+07:00
- **Runner Script:** `exhaustive_affine_runner.py`
- **Candidate Pool:** 374 affine base pairs $(BASE_0, BASE_1)$ where:
  - $BASE_0 \in [704, 816]$, step 8 (15 values)
  - $BASE_1 \in [3420, 3612]$, step 8 (25 values)
  - Excluding previously rejected $(800, 3604)$
- **Result:**
  - **WINNING ATTEMPT:** Attempt #172
  - **CONFIRMED BASE ORIGINS:**
    - $\mathbf{BASE_0 = 800\text{ Hz}}$
    - $\mathbf{BASE_1 = 3500\text{ Hz}}$ (Note: $3500 \equiv 4 \pmod 8$, perfectly matching the $+4\text{ Hz}$ staggered lattice!)
  - **WINNING SESSION TELEMETRY:**
    - In-Session Fit: $f_0 = 2584\text{ Hz}$, $f_1 = 5260\text{ Hz}$
    - $\text{initial\_state} = (2584 - 800) / 8 = 1784 / 8 = 223$ (`0xdf`)
    - $\text{terminal\_state} = (5260 - 3500) / 8 = 1760 / 8 = 220$ (`0xdc`)
    - Wire Payload: `bytes([terminal_state, initial_state]).hex()` = `"dcdf"`
  - **SERVER RESPONSE (158 Bytes):**
    ```
    [+] PHASE LOCK CONFIRMED
    --- TOPOLOGY REGISTER ---
    B4_GEN: [-1, -3, -2, -2, -2, 3, -3, -2, 1, 2, 1, 3, -1, 3, -1, 1]
    --- END REGISTER ---
    homology_invariant> 
    ```
  - **RUN SUMMARY:**
    - Total Attempts: 172
    - Rejections: 171
    - Status: **PHASE LOCK CONFIRMED -> STAGE 3 UNLOCKED (TOPOLOGY REGISTER / B4 BRAID GROUP)**

---

## 14. Live Probe #7: Stage 3 Homology Invariant "-3" Probe (Session 38)

- **Timestamp:** 2026-10-02T01:51:06+07:00
- **Runner Script:** `stage3_client.py -3`
- **Objective:** Controlled test of submitting `-3` to `homology_invariant>` prompt.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - In-Session Fit: $f_0 = 1040\text{ Hz}$, $f_1 = 3780\text{ Hz}$
  - Channel States: $S_0 = (1040 - 800) / 8 = 30$ (`0x1e`), $S_1 = (3780 - 3500) / 8 = 35$ (`0x23`)
  - Stage 2 Payload: `"231e"`
  - Server Stage 2 Output: `[+] PHASE LOCK CONFIRMED` (Re-verified base mapping!)
- **Stage 3 Register Received (Dynamic per connection):**
  - Prompt: `homology_invariant> `
  - Active Braid Word: `B4_GEN: [2, -1, 2, 3, 3, 3, 3, -2, 3, -2, -3, -1, -2, 2, -3, 1]`
- **Arithmetic Analysis:**
  - **Active Session (Session 38):**
    - Raw Integer Sum: $8$
    - Positive generators: 9
    - Negative generators: 7
    - True Exponent Sum ($H_1(B_4, \mathbb{Z})$ abelianization / writhe): $9 - 7 = 2$
  - **Historical Session (Attempt 172):**
    - Raw Integer Sum: $-3$
    - Positive generators: 7
    - Negative generators: 9
    - True Exponent Sum: $7 - 9 = -2$
- **Submission:** `-3\n`
- **Result:**
  - Server returned: 0 bytes (EOF / Immediate socket disconnect)
  - Status: **REJECTED (0B EOF)**
- **Key Findings:**
  1. `B4_GEN` is randomized dynamically per TCP connection (not static).
  2. The historical value `-3` was the integer sum of generator indices in Attempt 172, not the exponent sum (which was `-2`).
  3. Static `-3` submitted to a fresh connection whose braid word has exponent sum $2$ and integer sum $8$ is immediately rejected by the server.

---

## 15. Live Probe #8: Atomic Dynamic Exponent Sum Invariant (Session 39)

- **Timestamp:** 2026-10-02T01:58:07+07:00
- **Runner Script:** `stage3_client.py` (Patched for atomic dynamic submission on same socket)
- **Objective:** Submit standard $H_1(B_4, \mathbb{Z})$ abelianization exponent sum $\text{count}(>0) - \text{count}(<0)$ dynamically on the exact same open socket.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - In-Session Fit: $f_0 = 2728\text{ Hz}$, $f_1 = 5012\text{ Hz}$
  - Channel States: $S_0 = (2728 - 800) / 8 = 241$ (`0xf1`), $S_1 = (5012 - 3500) / 8 = 189$ (`0xbd`)
  - Stage 2 Payload: `"bdf1"`
  - Server Stage 2 Output: `[+] PHASE LOCK CONFIRMED` (100% stable!)
- **Stage 3 Register Received:**
  - `B4_GEN: [-3, 2, 1, -2, -3, 1, 2, 2, -2, -3, -3, -2, -2, -1, 3, -2]`
  - Length: 16
  - Positive Generators ($>0$): `[2, 1, 1, 2, 2, 3]` $\implies \text{count} = 6$
  - Negative Generators ($<0$): `[-3, -2, -3, -2, -3, -3, -2, -2, -1, -2]` $\implies \text{count} = 10$
  - Exponent Sum Invariant: $6 - 10 = -4$
  - Raw Integer Sum: $-12$
- **Atomic Submission on Same Socket:** `"-4\n"`
- **Result:**
  - Server returned: 0 bytes (EOF / Immediate disconnect)
  - Round-trip time: Socket closed immediately by server
  - Status: **REJECTED (0B EOF)**
- **Conclusion:**
  - The standard abelianization exponent sum $\text{count}(>0) - \text{count}(<0)$ is NOT the invariant accepted by `homology_invariant>`.

---

## 16. Live Probe #9: Braid Closure Cycle Invariant Probe (Session 42)

- **Timestamp:** 2026-10-02T02:04:23+07:00
- **Runner Script:** `stage3_client.py` (Patched for disjoint cycle count calculation)
- **Objective:** Submit number of disjoint cycles in the induced $S_4$ permutation $\mu = \text{len}(\text{cycles})$ dynamically on the exact same open socket.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - In-Session Fit: $f_0 = 1760\text{ Hz}$, $f_1 = 5076\text{ Hz}$
  - Channel States: $S_0 = (1760 - 800) / 8 = 120$ (`0x78`), $S_1 = (5076 - 3500) / 8 = 197$ (`0xc5`)
  - Stage 2 Payload: `"c578"`
  - Server Stage 2 Output: `[+] PHASE LOCK CONFIRMED`
- **Stage 3 Register Received:**
  - `B4_GEN: [-3, -1, 2, -3, 3, -3, -3, 1, -1, -2, 1, -3, -3, 1, -1, 3]`
  - Length: 16
  - Induced $S_4$ Permutation: `{1: 1, 2: 2, 3: 3, 4: 4}` (Pure Braid $w \in P_4$!)
  - Cycle Decomposition: `[[1], [2], [3], [4]]`
  - Number of Disjoint Cycles: `4`
  - Permutation Parity: `+1`
- **Atomic Submission on Same Socket:** `"4\n"`
- **Result:**
  - Server returned: 0 bytes (EOF / Immediate disconnect)
  - Status: **REJECTED (0B EOF)**
- **Conclusion:**
  ---

## 17. Live Probe #10: Standard Total Linking Number Invariant Probe (Session 43)

- **Timestamp:** 2026-10-02T02:08:57+07:00
- **Runner Script:** `stage3_client.py` (Patched for full topological strand tracking & $Lk_{\text{tot}} = S_{\text{inter}} / 2$)
- **Objective:** Submit standard total linking number $Lk_{\text{tot}} = \sum_{a<b} Lk(K_a, K_b)$ dynamically on the exact same open socket.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - In-Session Fit: $f_0 = 1848\text{ Hz}$, $f_1 = 4612\text{ Hz}$
  - Channel States: $S_0 = (1848 - 800) / 8 = 131$ (`0x83`), $S_1 = (4612 - 3500) / 8 = 139$ (`0x8b`)
  - Stage 2 Payload: `"8b83"`
  - Server Stage 2 Output: `[+] PHASE LOCK CONFIRMED` (100% stable!)
- **Stage 3 Register Received:**
  - `B4_GEN: [1, 1, -2, 1, 2, 1, 3, 3, -1, 1, 3, 3, 3, 2, -2, -2]`
  - Length: 16
  - Induced $S_4$ Permutation: `{1: 4, 2: 1, 3: 3, 4: 2}`
  - Closure Components: `[[1, 4, 2], [3]]` ($\mu = 2$)
  - Internal Crossings: 8 crossings (ignored for linking number)
  - Inter-component Crossings: 8 crossings with signs `[-1, +1, +1, -1, +1, +1, -1, -1]`
  - $S_{\text{inter}} = \sum \text{sign}(g) = 0$
  - Standard Pairwise Total Linking Number: $Lk_{\text{tot}} = S_{\text{inter}} / 2 = 0$
- **Atomic Submission on Same Socket:** `"0\n"`
- **Result:**
  - Server returned: 0 bytes (EOF / Immediate disconnect)
  - Status: **REJECTED (0B EOF)**
- **Conclusion:**
  - The standard total linking number $Lk_{\text{tot}} = 0$ (and correspondingly $S_{\text{inter}} = 0$) is NOT the invariant accepted by `homology_invariant>`.

---

## 18. Live Probe #11: Reduced Burau Trace Scalar Invariant Probe (Session 44)

- **Timestamp:** 2026-10-02T02:19:35+07:00
- **Runner Script:** `stage3_client.py` (Patched for exact reduced Burau representation $\rho(w)|_{t=-1}$ and scalar $3 - \text{Tr}(\rho(w))$)
- **Objective:** Controlled test of hypothesis: $\text{homology\_invariant} = \text{Tr}(I - \rho(w)) = 3 - \text{Tr}(\rho(w)|_{t=-1})$.
- **Session Telemetry:**
  - Target: `34.116.80.78:7878`
  - In-Session Fit: $f_0 = 1456\text{ Hz}$, $f_1 = 5028\text{ Hz}$
  - Channel States: $S_0 = (1456 - 800) / 8 = 82$ (`0x52`), $S_1 = (5028 - 3500) / 8 = 191$ (`0xbf`)
  - Stage 2 Payload: `"bf52"`
  - Server Stage 2 Output: `[+] PHASE LOCK CONFIRMED` (100% stable!)
- **Stage 3 Register Received:**
  - `B4_GEN: [3, -2, 1, -3, -3, -2, 2, -2, 1, 3, -2, -3, -1, -2, 2, -3]`
  - Length: 16
  - $\rho(w)|_{t=-1}$:
    $$\begin{pmatrix} 6 & -12 & -5 \\ 3 & -7 & -3 \\ 4 & -7 & -3 \end{pmatrix}$$
  - $\text{Tr}(\rho(w)): 6 + (-7) + (-3) = -4$
  - Candidate Scalar: $3 - \text{Tr}(\rho(w)) = 3 - (-4) = 7$
  - Diagnostics:
    - $\det(\rho(w)) = 1$
    - $\text{rank}(I_3 - \rho(w)) = 2$
    - $\det(I_3 - \rho(w)) = 0$
- **Atomic Submission on Same Socket:** `"7\n"`
- **Result:**
  - Server returned: 0 bytes (EOF / Immediate disconnect)
  - Status: **REJECTED (0B EOF)**
- **Conclusion:**
  - The reduced Burau trace scalar $3 - \text{Tr}(\rho(w)|_{t=-1})$ is NOT the invariant accepted by `homology_invariant>`.










