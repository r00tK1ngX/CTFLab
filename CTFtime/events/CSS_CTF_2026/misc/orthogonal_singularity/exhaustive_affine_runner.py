#!/usr/bin/env python3
import sys, time, struct, subprocess, hashlib, csv, os
import numpy as np
from scipy.signal import chirp, hilbert
from scipy.optimize import minimize
from pwn import *

context.log_level = 'error' # Keep clean for logging

HOST = '34.116.80.78'
PORT = 7878
POW_SOLVER = '/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/misc/orthogonal_singularity/pow_solver'
CSV_LOG = '/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/misc/orthogonal_singularity/affine_test_log.csv'

# Generate candidate pairs
BASE0_CHOICES = list(range(704, 817, 8)) # 15 values: 704..816
BASE1_CHOICES = list(range(3420, 3613, 8)) # 25 values: 3420..3612

# Order pairs: prioritize proximity to (816, 3612) and round anchors
all_pairs = []
for b0 in BASE0_CHOICES:
    for b1 in BASE1_CHOICES:
        # Exclude already rejected pair: (800, 3604)
        if b0 == 800 and b1 == 3604:
            continue
        # Distance metric to (816, 3612)
        dist = ((816 - b0) / 8)**2 + ((3612 - b1) / 8)**2
        all_pairs.append((dist, b0, b1))

# Sort by distance
all_pairs.sort(key=lambda x: x[0])
candidate_queue = [(b0, b1) for (_, b0, b1) in all_pairs]

print(f"[*] Total candidate pairs to evaluate: {len(candidate_queue)}")

# Initialize CSV log if not present
if not os.path.exists(CSV_LOG):
    with open(CSV_LOG, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['attempt', 'BASE0', 'BASE1', 'f0', 'f1', 'initial', 'terminal', 'payload', 'resp_len', 'response', 'status', 'rtt_ms'])

def solve_pow(line):
    prefix = line.split('SHA256(')[1].split(' +')[0].strip()
    bits = int(line.split('>=')[1].strip())
    res = subprocess.check_output([POW_SOLVER, prefix, str(bits)])
    return res.strip().decode()

def recover_f0_f1_fast(audio):
    fs = 16000
    t = np.linspace(0, 1.0, 16000, endpoint=False)
    s_a = hilbert(audio)
    
    spec0 = np.abs(np.fft.rfft(audio[:1024] * np.hamming(1024), 8192))
    f0_init = np.fft.rfftfreq(8192, 1/fs)[np.argmax(spec0)]
    spec1 = np.abs(np.fft.rfft(audio[-1024:] * np.hamming(1024), 8192))
    f1_init = np.fft.rfftfreq(8192, 1/fs)[np.argmax(spec1)]
    
    def loss(p):
        c = chirp(t, f0=p[0], t1=1.0, f1=p[1], method='quadratic', vertex_zero=True)
        return -np.abs(np.dot(s_a, c))
    
    res = minimize(loss, [f0_init, f1_init], method='Nelder-Mead')
    corr = -res.fun
    best_f0 = round(res.x[0])
    best_f1 = round(res.x[1])
    
    # Fallback to multi-grid if correlation is low
    if corr < 80000000:
        for d0 in [-20, -10, 10, 20]:
            for d1 in [-40, -20, 20, 40]:
                r = minimize(loss, [f0_init + d0, f1_init + d1], method='Nelder-Mead')
                if -r.fun > corr:
                    corr = -r.fun
                    best_f0 = round(r.x[0])
                    best_f1 = round(r.x[1])
                    
    f0_snapped = int(round(best_f0 / 8.0) * 8)
    f1_snapped = int(round((best_f1 - 4) / 8.0) * 8 + 4)
    return f0_snapped, f1_snapped, corr

attempt = 0
rejections = 0
unusual_responses = []

while candidate_queue:
    attempt += 1
    t0_conn = time.time()
    try:
        io = remote(HOST, PORT)
        line = io.recvline().decode()
        nonce = solve_pow(line)
        io.recvuntil(b'nonce> ')
        io.sendline(nonce.encode())
        
        resp = io.recvuntil(b'f_bounds [hex]> ')
        burst_hex = resp.split(b'--- EMISSION BURST ---\n')[1].split(b'\n--- END BURST ---')[0].decode().strip()
        raw_bytes = bytes.fromhex(burst_hex)
        audio = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float64)
        
        f0, f1, corr = recover_f0_f1_fast(audio)
        if f0 % 8 != 0 or (f1 - 4) % 8 != 0:
            print(f"[!] Warning attempt {attempt}: Lattice check failed (f0={f0}, f1={f1}), retrying socket...")
            io.close()
            continue
            
        # Find first valid candidate in queue for this session
        chosen_idx = None
        for i, (b0, b1) in enumerate(candidate_queue):
            init = (f0 - b0) // 8
            term = (f1 - b1) // 8
            if 0 <= init <= 255 and 0 <= term <= 255:
                chosen_idx = i
                break
                
        if chosen_idx is None:
            print(f"[!] No candidate valid for session f0={f0}, f1={f1}")
            io.close()
            continue
            
        b0, b1 = candidate_queue.pop(chosen_idx)
        initial_state = (f0 - b0) // 8
        terminal_state = (f1 - b1) // 8
        payload = bytes([terminal_state, initial_state]).hex()
        
        t_send = time.time()
        io.sendline(payload.encode('ascii'))
        server_out = io.recvall(timeout=5.0)
        t_recv = time.time()
        rtt_ms = (t_recv - t_send) * 1000.0
        io.close()
        
        resp_len = len(server_out)
        resp_str = repr(server_out)
        
        if resp_len > 0:
            status = 'SUCCESS'
            print(f"\n" + "="*60)
            print(f"[!!!] SUCCESS / ADVANCED at attempt {attempt}!")
            print(f"      BASE0 = {b0}, BASE1 = {b1}")
            print(f"      f0 = {f0}, f1 = {f1}")
            print(f"      initial = {initial_state}, terminal = {terminal_state}")
            print(f"      payload = {payload}")
            print(f"      Server response ({resp_len} bytes):")
            print(server_out.decode(errors='replace'))
            print("="*60 + "\n")
            with open(CSV_LOG, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([attempt, b0, b1, f0, f1, initial_state, terminal_state, payload, resp_len, resp_str, status, f"{rtt_ms:.1f}"])
            break
        else:
            status = 'REJECTED'
            rejections += 1
            if attempt % 10 == 0 or attempt <= 5:
                print(f"[Attempt {attempt:03d}] BASE=({b0}, {b1}) f=({f0}, {f1}) -> s=({initial_state}, {terminal_state}) payload={payload} -> 0B EOF ({rtt_ms:.1f} ms) | Remaining: {len(candidate_queue)}")
                
            with open(CSV_LOG, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([attempt, b0, b1, f0, f1, initial_state, terminal_state, payload, resp_len, resp_str, status, f"{rtt_ms:.1f}"])
                
    except Exception as e:
        print(f"[-] Error at attempt {attempt}: {e}")
        try:
            io.close()
        except:
            pass
        time.sleep(0.5)

print("\n=== RUN COMPLETED ===")
print(f"Total attempts made: {attempt}")
print(f"Total rejections: {rejections}")
print(f"Remaining candidates in queue: {len(candidate_queue)}")
