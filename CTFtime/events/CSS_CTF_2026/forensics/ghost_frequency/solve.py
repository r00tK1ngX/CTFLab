#!/usr/bin/env python3
"""
Forensics Solver for 'Ghost Frequency' [Forensics] (344 pts)
Event: CSS CTF 2026: Return of Nexus
Target: https://ctf.cybersecurity.sydney/challenges
Author: r00tK1ngX (Team: DTU_CTF)

Methodology:
1. Demux Stereo Audio (48000 Hz):
   - Channel 1 (Left): SSTV Visual Diagnostic screen (Martin M1 / SSTV).
     Decoded via Python `sstv` package -> Console output providing:
     * Packet Bus: Bell 202 / 1200 baud / 8N1
     * Archive: GZIP (Magic 1F8B, size 5757 bytes)
     * FEC parity relations:
       FEC A: D0 ^ D1 ^ D2 ^ D3 = PA
       FEC B: D4 ^ D5 ^ D6 ^ D7 = PB
     * Authoritative CRC32 table for filtering stale retries.
   - Channel 2 (Right): Bell 202 AFSK (Mark 1200 Hz, Space 2200 Hz, 1200 baud).
2. Bell 202 Demodulation:
   - Instantaneous frequency discrimination via Hilbert transform.
   - Threshold at 1700 Hz (Center frequency).
   - Clock sync: 40 samples per bit (48000 / 1200).
   - UART 8N1 bit extraction (LSB first, idle=1, start=0, stop=1).
3. Packet Parsing & FEC Reconstruction:
   - Extract `NXPKT` packets for SESSION NX-771.
   - Filter stale retries using authoritative CRC32 (reject D6 retry 1, accept retry 2).
   - Reconstruct missing D2 = D0 ^ D1 ^ D3 ^ PA.
   - Reconstruct missing D5 = D4 ^ D6 ^ D7 ^ PB.
4. Gzip & POSIX Tar Extraction:
   - Concatenate D0..D7 and trim to 5757 bytes.
   - Restore corrupted gzip magic header (0x1F, 0x8B).
   - Decompress gzip -> POSIX tar archive containing NX-771/final_message.txt.
   - Flag recovered: CSSCTF{th3_gh0st_fr3qu3ncy_w4s_n3v3r_s1l3nt}.
"""

import os
import re
import zlib
import gzip
import base64
import tarfile
import wave
import numpy as np
from scipy.signal import hilbert

SRC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
WAV_PATH = os.path.join(SRC_DIR, "KBR17_blackbox.wav")
CH2_PATH = os.path.join(SRC_DIR, "ch2.wav")

def extract_channel2():
    if not os.path.exists(CH2_PATH):
        with wave.open(WAV_PATH, "rb") as w:
            n_channels = w.getnchannels()
            fs = w.getframerate()
            raw = w.readframes(w.getnframes())
        data = np.frombuffer(raw, dtype=np.int16).reshape(-1, n_channels)
        ch2_data = data[:, 1].tobytes()
        with wave.open(CH2_PATH, "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(fs)
            out.writeframes(ch2_data)

def solve():
    extract_channel2()
    with wave.open(CH2_PATH, "rb") as w:
        fs = w.getframerate()
        raw = w.readframes(w.getnframes())

    audio = np.frombuffer(raw, dtype=np.int16).astype(float)
    audio /= np.max(np.abs(audio))

    # Instantaneous frequency via Hilbert transform
    analytic = hilbert(audio)
    freq = np.diff(np.unwrap(np.angle(analytic))) / (2 * np.pi) * fs
    kernel = np.ones(11) / 11
    freq_s = np.convolve(freq, kernel, mode="same")
    b = (freq_s < 1700).astype(int)

    # UART 8N1 demodulator
    spb = 40  # 48000 / 1200
    bytes_out = []
    i = 0
    n = len(b)
    while i < n - 10 * spb:
        if b[i] == 1 and b[i + 1] == 0:
            if b[i + 1 + int(0.5 * spb)] != 0:
                i += 1
                continue
            byte_val = 0
            for bit_i in range(8):
                bit = b[i + 1 + int((1.5 + bit_i) * spb)]
                byte_val |= (bit << bit_i)
            if b[i + 1 + int(9.5 * spb)] == 1:
                bytes_out.append(byte_val)
                i += int(9.5 * spb)
            else:
                i += 1
        else:
            i += 1

    full_text = bytes(bytes_out).decode("latin1", errors="ignore")
    lines = [l.strip() for l in full_text.split("\n") if l.strip()]

    packets = {}
    for line in lines:
        if "SESSION=NX-771" not in line:
            continue
        parts = line.split("|")
        pdict = {p.split("=", 1)[0]: p.split("=", 1)[1] for p in parts[1:] if "=" in p}
        ptype = pdict.get("TYPE")
        data_raw = base64.b64decode(pdict.get("DATA", ""))
        wire_crc = pdict.get("WIRECRC")
        if ptype == "DATA":
            seq = int(pdict["SEQ"])
            # Filter stale D6
            if seq == 6 and wire_crc != "2A18C562":
                continue
            packets[f"D{seq}"] = data_raw
        elif ptype == "PARITY":
            packets[f"P{pdict['GROUP']}"] = data_raw

    def xor_bytes(*arrs):
        res = bytearray(len(arrs[0]))
        for a in arrs:
            for idx in range(len(res)):
                res[idx] ^= a[idx]
        return bytes(res)

    # Recover D2 and D5
    packets["D2"] = xor_bytes(packets["D0"], packets["D1"], packets["D3"], packets["PA"])
    packets["D5"] = xor_bytes(packets["D4"], packets["D6"], packets["D7"], packets["PB"])

    # Reassemble GZIP stream
    archive_data = bytearray(b"".join(packets[f"D{i}"] for i in range(8))[:5757])
    archive_data[0] = 0x1F
    archive_data[1] = 0x8B

    tar_bytes = gzip.decompress(bytes(archive_data))
    tar_path = os.path.join(SRC_DIR, "decompressed.bin")
    with open(tar_path, "wb") as f:
        f.write(tar_bytes)

    with tarfile.open(tar_path, "r") as t:
        f = t.extractfile("NX-771/final_message.txt")
        content = f.read().decode()

    match = re.search(r"CSSCTF\{[^}]+\}", content)
    if match:
        flag = match.group(0)
        print("[+] Flag recovered:", flag)
        flag_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flag.txt")
        with open(flag_path, "w") as out_f:
            out_f.write(flag)
        return flag

if __name__ == "__main__":
    solve()
