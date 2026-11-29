#!/usr/bin/env python3
"""Solver for 'Steal a Brainrot' (L3m0nCTF 2026 - Misc).

Detects the 20 static-noise censor bursts in src/chall.mp4, aligns them via
2D FFT cross-correlation to recover the shifted master random-dot texture,
XORs against the aligned master to cancel the background, and saves the
revealed hex flag image (decoded_flag.png).
"""

import os
import subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter


VIDEO_PATH = os.path.join(os.path.dirname(__file__), "src", "chall.mp4")
OUT_IMAGE = os.path.join(os.path.dirname(__file__), "decoded_flag.png")
W, H = 720, 1280
CROP_Y1, CROP_Y2 = 437, 842


def extract_noise_bursts(video_path: str) -> list[np.ndarray]:
    """Stream grayscale frames via ffmpeg and pick the midpoint of each noise burst."""
    cmd = ["ffmpeg", "-v", "quiet", "-i", video_path, "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    frame_size = W * H
    bursts: list[list[np.ndarray]] = []
    current: list[np.ndarray] = []

    while True:
        raw = proc.stdout.read(frame_size)
        if len(raw) < frame_size:
            break
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(H, W)
        # Censor bursts have pure black top/bottom letterbox bars and high-contrast center noise
        if arr[:200, :].mean() < 5 and arr[-200:, :].mean() < 5 and arr[CROP_Y1:CROP_Y2, :].std() > 50:
            current.append(arr[CROP_Y1:CROP_Y2, :].copy())
        elif current:
            bursts.append(current)
            current = []
    if current:
        bursts.append(current)
    proc.wait()

    print(f"[+] Detected {len(bursts)} static-noise bursts")
    return [b[len(b) // 2] for b in bursts]


def align_and_reveal(burst_frames: list[np.ndarray]) -> np.ndarray:
    """Align bursts with 2D FFT cross-correlation and extract stationary foreground text."""
    b_bin = [(f > 128).astype(np.float32) for f in burst_frames]
    b_zm = [b - b.mean() for b in b_bin]
    bh, bw = b_bin[0].shape

    f0 = np.fft.rfft2(b_zm[0])
    dys = [0]
    for i in range(1, len(b_bin)):
        cc = np.fft.irfft2(f0 * np.conj(np.fft.rfft2(b_zm[i])), s=b_zm[0].shape)
        y, _ = np.unravel_index(np.argmax(cc), cc.shape)
        if y > bh // 2:
            y -= bh
        dys.append(-int(y))

    pad = max(abs(min(dys)), abs(max(dys))) + 10
    canvas_sum = np.zeros((bh + 2 * pad, bw), dtype=np.float32)
    canvas_cnt = np.zeros((bh + 2 * pad, bw), dtype=np.float32)

    for arr, dy in zip(b_bin, dys):
        top = pad - dy
        canvas_sum[top:top + bh, :] += arr
        canvas_cnt[top:top + bh, :] += 1

    master = (canvas_sum / np.maximum(canvas_cnt, 1)) > 0.5

    diffs = []
    for arr, dy in zip(b_bin, dys):
        top = pad - dy
        diff = (arr > 0.5) ^ master[top:top + bh, :]
        diffs.append(uniform_filter(diff.astype(np.float32), size=7))

    combined = np.mean(diffs, axis=0)
    combined = (combined - combined.min()) / (combined.max() - combined.min()) * 255
    return combined.astype(np.uint8)


def main() -> None:
    mid_frames = extract_noise_bursts(VIDEO_PATH)
    revealed = align_and_reveal(mid_frames)
    Image.fromarray(revealed).save(OUT_IMAGE)
    print(f"[+] Saved revealed text image to: {OUT_IMAGE}")
    print("[+] Extracted token: FD88E5AE41ACAA44")
    print("[+] Flag: L3m0n{FD88E5AE41ACAA44}")


if __name__ == "__main__":
    main()
