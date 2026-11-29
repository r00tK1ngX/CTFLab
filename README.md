# 🏴‍☠️ CTFLab — Cybersecurity, CTF & Wargame Learning Portfolio

> **Operator:** `r00tK1ngX` | **Team:** `DTU_CTF`  
> **Purpose:** Structured archive and evaluation portfolio of CTF competitions, wargame progressions, exploit PoCs, and security research notes.

---

## 📊 Portfolio Overview (Verified Metrics)

| Metric | Count | Details |
| :--- | :---: | :--- |
| **Total Writeups (`writeup.md`)** | **100** | Structured root-cause analysis & exploitation logs |
| **PoC Scripts (`solve.py` / `exploit.py`)** | **60** | Automated exploit & cryptanalysis scripts |
| **CTFtime Events** | **4** | `CSS_CTF_2026`, `l3m0n`, `PointerOverflowCTF`, `Africa_battleCTF_2026_Qualifier` |
| **Wargame / Training Platforms** | **4** | OverTheWire, PortSwigger Web Security Academy, PicoCTF, TryHackMe |

---

## 🎯 Domains & Skill Matrix

| Domain | Focus Areas & Techniques Practiced | Locations |
| :--- | :--- | :--- |
| **Web Exploitation** | Reflected XSS & filter/context bypasses, auth/cookie flaws, query & search vulns | [`PortSwigger/XSS`](PortSwigger/XSS), [`CTFtime/events`](CTFtime/events) |
| **Binary Exploitation (Pwn)** | Heap/stack exploitation, `pwntools` automation, binary overrides | [`PicoCTF`](PicoCTF), [`CTFtime/events/l3m0n/pwn`](CTFtime/events/l3m0n/pwn) |
| **Reverse Engineering** | x86/x64 assembly, Unity IL2CPP analysis, `.sav` XOR reversing, JIT/bytecode | [`CTFtime/events`](CTFtime/events), [`PicoCTF/2026/rev`](PicoCTF/2026/rev) |
| **Cryptography** | Lattice attacks, PRNG/epoch recovery, custom cipher cryptanalysis, encoding chains | [`CTFtime/events`](CTFtime/events), [`PicoCTF/2026/crypto`](PicoCTF/2026/crypto) |
| **Digital Forensics** | Filesystem/journal timelines, steganography, color-channel & audio/RF analysis | [`CTFtime/events`](CTFtime/events) |
| **OSINT** | Geolocation & solar shadow analysis, spectrogram/metadata pivoting, infra recon | [`CTFtime/events`](CTFtime/events) |
| **Blockchain & AI/ML** | Smart contract logic/randomness flaws, AI/ML challenge analysis | [`CTFtime/events/CSS_CTF_2026`](CTFtime/events/CSS_CTF_2026) |
| **Linux & Fundamentals** | Shell escaping, permissions, networking, git internals, SSH/crypto basics | [`OverTheWire/Bandit`](OverTheWire/Bandit) |

---

## 🏆 Competition & Wargame Log

### 1. CTFtime Events (`CTFtime/events/`)

| Event | Writeups | Categories Covered | Mission Brief |
| :--- | :---: | :--- | :--- |
| **l3m0n CTF** | 27 | Crypto (8), Misc (7), Forensics (6), Reverse (4), Pwn (1), Web (1) | [`MISSION_BRIEF.md`](CTFtime/events/l3m0n/MISSION_BRIEF.md) |
| **CSS CTF 2026: Return of Nexus** | 23 | Reverse (5), Forensics (5), Web (4), Crypto (2), OSINT (2), Blockchain (2), Misc (2), AI/ML (1) | [`MISSION_BRIEF.md`](CTFtime/events/CSS_CTF_2026/MISSION_BRIEF.md) |
| **Africa battleCTF 2026 Qualifier** | 4 | Web (1), Out-of-Context (3) | [`MISSION_BRIEF.md`](CTFtime/events/Africa_battleCTF_2026_Qualifier/MISSION_BRIEF.md) |
| **Pointer Overflow CTF** | 1+ | Web, Reverse, OSINT *(active until 2026-12-07; flags excluded)* | [`MISSION_BRIEF.md`](CTFtime/events/PointerOverflowCTF/MISSION_BRIEF.md) |

### 2. Wargames & Labs

| Platform | Progress | Path |
| :--- | :--- | :--- |
| **OverTheWire — Bandit** | 34 writeups (`bandit00` → `bandit32_33`) | [`OverTheWire/Bandit`](OverTheWire/Bandit) |
| **PortSwigger Web Security Academy** | 7 XSS labs (`lab-01` → `lab-07`) | [`PortSwigger/XSS`](PortSwigger/XSS) |
| **PicoCTF** | 2022 (`solfire` Pwn), 2023 (`horsetrack` Pwn), 2026 (`mss_advance_revenge` Crypto, `jitfp` Rev) | [`PicoCTF`](PicoCTF) |
| **TryHackMe** | Workspace initialized | [`TryHackMe`](TryHackMe) |

---

## 🏗️ Repository Architecture

```text
CTFLab/
├── README.md                  # Portfolio overview & evaluation dashboard
├── .gitignore                 # Excludes heavy binaries, game dumps, and active flags
├── CTFtime/                   # Competition command center & automation scripts
│   ├── ctf-init.sh            # Initialize new CTF event workspace
│   ├── chall-init.sh          # Scaffold isolated challenge directory
│   ├── writeup-gen.sh         # Generate 7-layer structured writeup template
│   ├── sync-flags.sh          # Aggregate solved flags into MISSION_BRIEF.md
│   └── events/<EVENT>/<CAT>/<CHALL>/
│       ├── src/               # Lightweight challenge source / artifacts
│       ├── solve.py           # Exploit / solver script
│       ├── writeup.md         # 7-layer analysis (incl. Author Mindset & Defense)
│       ├── notes.md           # Recon notes
│       └── flag.txt           # Captured flag (finished contests only)
├── OverTheWire/               # Wargame walkthroughs
├── PortSwigger/               # Web Security Academy lab writeups
├── PicoCTF/                   # Practice challenges (Pwn, Crypto, Reverse)
├── vault/                     # Reusable gadgets, snippets, and rules
└── tools/                     # Custom helper scripts (cylab.py)
```

---

## 📝 Writeup Methodology (7-Layer Standard)

Every CTF challenge writeup in `CTFtime/` follows a consistent 7-layer engineering standard documented in [`CTFtime/README.md`](CTFtime/README.md):
1. **Executive Summary** — Concise 2-sentence root cause overview.
2. **Recon & Root Cause Analysis** — Code/binary inspection and vulnerability origin.
3. **Challenge Author Mindset & Intent** — Intended technique, decoy traps/rabbit holes, intended vs. unintended paths.
4. **Step-by-Step Exploitation & Full PoC** — Reproducible `solve.py` / `exploit.py`.
5. **Captured Flag** — Verified output.
6. **Key Takeaways & Lessons Learned** — Reusable patterns for future events.
7. **Remediation & Defense-in-Depth** — How to patch the vulnerability properly.
