# 📝 RECON NOTES: FLAPPY BOARD (REVERSE ENGINEERING)
- **Target File:** `flappy_board` (ELF 64-bit LSB pie executable, x86-64, stripped)
- **Server:** `http://34.116.80.78:8765`
- **Category:** Reverse Engineering
- **Platform:** CSS CTF Semester 2 2026 (Challenge ID: 27, 80 pts)
- **Description:** 
  "The beacon reveals a stranded Polaris courier drone carrying a Nexus restoration packet. Its flight console, FLAPPY BOARD, still works, but corrupted departure timers hold it grounded and its controls change after every checkpoint. Guide it through three relay sectors before your twenty-minute connection expires, and recover the access key before the factions seal the channel.
  Flag Format: CSSCTF{...}"

## 1. Binary Triage & Protocol Analysis
- The binary is a graphical X11 game written in C, communicating with a remote server via `libcurl`.
- **API Endpoints:**
  1. `POST /api/attempt` (Empty body, `Content-Type: application/x-www-form-urlencoded`):
     - Acquires an exclusive 20-minute session.
     - Returns session `token` (64-byte hex string), `round=1`, `target=10`.
     - When busy: returns `HTTP 503 error=Server+busy.+Retry+shortly.`.
  2. `GET /api/attempt` (Header `Authorization: Bearer <token>`):
     - Returns current attempt state: `round`, `seed`, `target`, `wait_seconds`, `remaining_seconds`.
  3. `POST /api/complete` (Header `Authorization: Bearer <token>`):
     - Body: `round=%d&wait_ms=%d&ticks=%d&score=%d&flaps=%s`
     - Submits flight replay.
     - `round`: round 1, 2, or 3.
     - `wait_ms`: departure delay in milliseconds (`wait_seconds * 1000`).
     - `ticks`: total simulation ticks elapsed.
     - `score`: final score reached (`target`).
     - `flaps`: comma-separated tick numbers when the flap action was executed.
     - If round 3 is completed, server returns `round=4&flag=CSSCTF{...}`.

## 2. Physics Engine Decompilation
- **RNG:** 32-bit XORShift: `x ^= x << 13; x ^= x >> 17; x ^= x << 5;`
- **Initial Bird State:** `y = 0xf000` (61440), `vy = 0`, `score = 0`, `ticks = 0`.
- **Pipes Initialization (5 pipes):**
  - Stride between pipes: `270 << 8 = 69120`.
  - Initial pipe positions: `pipe[i].x = ((i * 270) + 1040) << 8`.
  - Gap center: `pipe[i].y_gap = (xorshift32(&rng) % 231) + 125`.
- **Tick Step (60 Hz):**
  - If flap: `vy = -1724`.
  - Else: `vy = min(vy + 67, 2048)`.
  - `y += vy`, `ticks += 1`.
  - Pipe horizontal movement: `pipe[i].x -= 717`.
  - Boundaries: `3072 < y <= 119807`.
  - Pipe Hitbox: `0x7800 < pipe.x <= 0xd3ff` (30720 to 54271).
  - Pipe Collision:
    - `y - 3071 <= (pipe.y_gap - 87) << 8`
    - `y + 3071 >= (pipe.y_gap + 87) << 8`
  - Scoring: `pipe.x <= 0x77ff && !pipe.scored` -> `score += 1`.
  - Pipe Recycling: when `pipe.x < -17408`: `pipe.x = max_x + 69120`, new `y_gap`.

## 3. Exploit / Solver Architecture
- The key-changing mechanism is purely client-side rendering inside the X11 GUI.
- The server validation only verifies the physics replay: `(seed, target, flaps, ticks, wait_ms)`.
- Implemented `fast_solver.c` in C with 2D reachability DP:
  - Precomputes all pipe obstacles up to 4000 ticks.
  - Explores safe flight states `(y, vy)` per tick.
  - Backtracks the exact flap ticks.
  - Solves 30 pipes in ~0.2 seconds.
- `auto_solve.py` polls `/api/attempt`, claims the 20-minute session slot as soon as available, computes each round, submits to `/api/complete`, and retrieves the flag.
