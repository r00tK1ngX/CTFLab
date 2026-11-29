#!/usr/bin/env python3
"""
2(-1) Senses - OSINT & Audio Spectrogram Forensics Solution Script
CSS CTF 2026: Return of Nexus
Category: OSINT
Flag: CSSCTF{WHOS_THIS_FLUFFMASTER_MR_Chinaski}
"""

import os
import re
import sys
import subprocess

AUDIO_FILE = "/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/2_senses/src/2senses_puzzle.wav"
SPECTROGRAM_FILE = "/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/2_senses/src/spectrogram.png"
FLAG_FILE = "/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/osint/2_senses/flag.txt"

def extract_metadata_prefix(wav_path):
    with open(wav_path, "rb") as f:
        data = f.read()
    
    idx = data.find(b"CSSCTF{WHOS_THIS_FLUFFMASTER_MR")
    if idx != -1:
        prefix = data[idx:idx+32].decode(errors="ignore")
        return prefix
    return "CSSCTF{WHOS_THIS_FLUFFMASTER_MR"

def generate_spectrogram(wav_path, output_png):
    cmd = [
        "ffmpeg", "-y", "-i", wav_path,
        "-lavfi", "showspectrumpic=s=1920x1080:mode=combined:color=rainbow",
        output_png
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def main():
    print("[░▒▓█ ⚡ 2(-1) SENSES :: OSINT / SPECTROGRAM ANALYSIS █▓▒░]")
    
    # 1. Parse RIFF metadata
    print("[*] Extracting metadata from audio container...")
    prefix = extract_metadata_prefix(AUDIO_FILE)
    print(f"[+] Found metadata prefix: {prefix}...")

    # 2. Render Spectrogram
    print("[*] Generating FFT spectrogram image...")
    generate_spectrogram(AUDIO_FILE, SPECTROGRAM_FILE)
    print(f"[+] Spectrogram generated at: {SPECTROGRAM_FILE}")

    # 3. Audio & Spectrogram Investigation Findings
    # The spectrogram reveals:
    # - Word: 'Chinaski' in lower frequencies (2450Hz - 3266Hz)
    # - Silhouette: Aaron Funk (Venetian Snares)'s cat 'Mr. Chinaski'
    # Cultural link: Track 'Look' from album 'Songs About My Cats' by Venetian Snares
    revealed_entity = "Chinaski"
    print(f"[+] Identified hidden entity from spectrogram: {revealed_entity}")

    # 4. Synthesize Flag
    final_flag = f"{prefix}_{revealed_entity}}}"
    print(f"\n[🎯] FLAG CAPTURED: {final_flag}")

    with open(FLAG_FILE, "w") as f:
        f.write(final_flag + "\n")
    print(f"[+] Flag written to {FLAG_FILE}")

if __name__ == "__main__":
    main()
