#!/usr/bin/env python3
"""
ASIS CTF Quals 2026 - Misc / Mic Check
Challenge: Proportionally-Spaced Seven-Segment ASCII Decoding under Top-Row Horizontal Drift.
Problem:
  - Five blocks of 3-row ASCII art displaying vintage LED / seven-segment characters in leetspeak.
  - Top-row underscores suffered horizontal whitespace drift (1-2 columns) due to copy-paste / renderer damage.
  - Slicing strictly by column produces gibberish ('cl9ss1l' for block 2, 'unc3rt4n1' for block 4).
Solution:
  1. Exhaustive dynamic tiling of the pixel-accurate lower two rows.
  2. Conservation of top underscore count: Total underscores in row 1 is invariant under horizontal shift.
  3. Enumerate the small twin-glyph search space (only 4/9, l/c, u/0 differ by top segment).
  4. De-leet candidates and cross-verify with English dictionary to produce a provably unique decode.
"""

from itertools import product
from pathlib import Path
import sys

# Embedded challenge data from readouts.txt
RAW_READOUTS = r"""[1]  _       _   _       _        
    |_  |_| |_|  _| | |  _| |  |  
    |     | |\   _| |/|  _| |_ |_ 

[2]  _       _   _   _     
    |   |   |_| |_  |_   | |  
    |_  |_    |  _|  _|  | |_ 

[3]      _            _  
    |_|  _| |   |   | | 
    | |  _| |_  |_  |_| 

[4]      _   _   _   _  _|_      _ 
    | | | | |    _| |_|  |  |_| | | |
    |_| | | |_   _| |\   |    | | | |

[5]  _   _        
     _| |_| |_| | 
     _| |\    | .
"""

# Custom seven-segment font extracted from challenge art
# Format: character -> (top_underscore_count, middle_row_pattern, bottom_row_pattern)
GLYPHS = {
    "0": (1, "| |", "|_|"),
    "1": (0, "|  ", "|  "),
    "3": (1, " _|", " _|"),
    "4": (0, "|_|", "  |"),
    "9": (1, "|_|", "  |"),
    "s": (1, "|_ ", " _|"),
    "c": (1, "|  ", "|_ "),
    "f": (1, "|_ ", "|  "),
    "h": (0, "|_|", "| |"),
    "l": (0, "|  ", "|_ "),
    "n": (1, "| |", "| |"),
    "r": (1, "|_|", "|\\ "),
    "t": (2, " | ", " | "),   # crossbar: '_|_' across the top
    "u": (0, "| |", "|_|"),
    "w": (0, "| |", "|/|"),
    "!": (0, "|  ", ".  "),
}

# Twin glyph lookup: identical lower two rows, differing only in top segment
TWINS = {}
for ch, (_, m, b) in GLYPHS.items():
    TWINS.setdefault((m, b), []).append(ch)

LEET = {"4": "a", "3": "e", "1": "i", "0": "o", "9": "g", "5": "s"}


def deleet(text: str) -> str:
    return "".join(LEET.get(ch, ch) for ch in text)


def tile(mid: str, bot: str):
    """Dynamically covers all inked columns of the lower two rows with valid glyph patterns."""
    width = max(len(mid), len(bot))
    mid, bot = mid.ljust(width), bot.ljust(width)
    ink = {c for c in range(width) if mid[c] != " " or bot[c] != " "}

    def walk(start, claimed):
        pending = sorted(c for c in ink if c >= start)
        if not pending:
            if claimed == ink:
                yield []
            return
        col = pending[0]
        for left in range(max(0, col - 2), col + 1):
            for ch, (_, m, b) in GLYPHS.items():
                cells, ok = set(), True
                for row, pattern in ((mid, m), (bot, b)):
                    for i, want in enumerate(pattern):
                        if want == " ":
                            continue
                        c = left + i
                        if c >= width or row[c] != want:
                            ok = False
                            break
                        cells.add(c)
                    if not ok:
                        break
                if not ok or min(cells) != col:
                    continue
                for rest in walk(max(cells) + 1, claimed | cells):
                    yield [(left, ch)] + rest

    return list(walk(0, set()))


def load_words():
    """Loads system English wordlist or falls back to domain dictionary."""
    for path in ("/usr/share/dict/words", "/usr/dict/words"):
        p = Path(path)
        if p.exists():
            words = {w.strip().lower() for w in p.read_text(errors="ignore").split()}
            if len(words) > 1000:
                return words
    return {"farewell", "classic", "hello", "uncertain", "era"}


def decode(block: list, words: set):
    """Decodes a single 3-row block by tiling and resolving top segment count."""
    top, mid, bot = ("    " + row[4:] for row in block)
    want_tops = top.count("_")

    found = []
    for parse in tile(mid, bot):
        options = [TWINS[(GLYPHS[ch][1], GLYPHS[ch][2])] for _, ch in parse]
        for combo in product(*options):
            if sum(GLYPHS[c][0] for c in combo) != want_tops:
                continue
            leet = "".join(combo)
            word = deleet(leet).strip("!.,?")
            if word in words:
                found.append((leet, word, [(l, c) for (l, _), c in zip(parse, combo)]))
    return found


def main():
    argv = [a for a in sys.argv[1:] if a != "-v"]
    verbose = "-v" in sys.argv[1:]

    if argv:
        text = Path(argv[0]).read_text()
    else:
        text = RAW_READOUTS

    blocks = [b.split("\n")[:3] for b in text.split("\n\n") if b.strip()]
    words = load_words()

    print("[*] Decoding 7-Segment ASCII LED Blocks with Drifted Top Row...")
    parts = []
    for i, block in enumerate(blocks, 1):
        found = decode(block, words)
        readings = {(leet, word) for leet, word, _ in found}
        if len(readings) != 1:
            raise SystemExit(f"[-] Block {i}: Expected unique reading, got: {sorted(readings)}")
        leet, word, parse = found[0]
        parts.append(leet)
        print(f"  [Block {i}] {leet:<12} -> {word}")

        if verbose:
            width = max(len(r) for r in block)
            for left, ch in parse:
                cell = [r.ljust(width)[left:left + 3] for r in block]
                print(f"         col {left:>2}  {cell[0]!r} {cell[1]!r} {cell[2]!r}  -> {ch}")

    flag = "ASIS{" + "_".join(parts) + "}"
    print(f"\n[💎] EXPLOIT SUCCESSFUL! FLAG: {flag}\n")


if __name__ == "__main__":
    main()
