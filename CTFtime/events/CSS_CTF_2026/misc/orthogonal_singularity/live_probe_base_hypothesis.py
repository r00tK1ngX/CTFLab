#!/usr/bin/env python3
import sys, time, struct, subprocess, hashlib
import numpy as np
from scipy.signal import chirp, hilbert
from scipy.optimize import minimize
from pwn import *

context.log_level = 'info'

HOST = '34.116.80.78'
PORT = 7878

def recover_f0_f1(audio):
    fs = 16000
    t = np.linspace(0, 1.0, 16000, endpoint=False)
    s_a = hilbert(audio)
    
    spec0 = np.abs(np.fft.rfft(audio[:1024] * np.hamming(1024), 8192))
    f0_init = np.fft.rfftfreq(8192, 1/fs)[np.argmax(spec0)]
    spec1 = np.abs(np.fft.rfft(audio[-1024:] * np.hamming(1024), 8192))
    f1_init = np.fft.rfftfreq(8192, 1/fs)[np.argmax(spec1)]
    
    best_corr = 0
    best_f0 = None
    best_f1 = None
    
    for d0 in [-20, -10, 0, 10, 20]:
        for d1 in [-40, -20, 0, 20, 40]:
            def loss(p):
                c = chirp(t, f0=p[0], t1=1.0, f1=p[1], method='quadratic', vertex_zero=True)
                return -np.abs(np.dot(s_a, c))
            res = minimize(loss, [f0_init + d0, f1_init + d1], method='Nelder-Mead')
            corr = -res.fun
            if corr > best_corr:
                best_corr = corr
                best_f0 = round(res.x[0])
                best_f1 = round(res.x[1])
                
    f0_snapped = int(round(best_f0 / 8.0) * 8)
    f1_snapped = int(round((best_f1 - 4) / 8.0) * 8 + 4)
    
    return f0_snapped, f1_snapped, best_corr, best_f0, best_f1

print(f"[*] Target: {HOST}:{PORT}")
io = remote(HOST, PORT)

line = io.recvline().decode()
print("[+] Handshake:", line.strip())

prefix = line.split('SHA256(')[1].split(' +')[0].strip()
bits = int(line.split('>=')[1].strip())
print(f"[*] PoW prefix={prefix}, difficulty bits={bits}")

pow_solver = '/home/r00tK1ngX/CTFLab/CTFtime/events/CSS_CTF_2026/misc/orthogonal_singularity/pow_solver'
t0_pow = time.perf_counter()
res = subprocess.check_output([pow_solver, prefix, str(bits)])
nonce = res.strip().decode()
pow_time = time.perf_counter() - t0_pow
print(f"[+] PoW solved in {pow_time:.2f}s, nonce={nonce}")

io.recvuntil(b'nonce> ')
io.sendline(nonce.encode())

print("[*] Receiving emission burst...")
resp = io.recvuntil(b'f_bounds [hex]> ')
burst_hex = resp.split(b'--- EMISSION BURST ---\n')[1].split(b'\n--- END BURST ---')[0].decode().strip()
raw_bytes = bytes.fromhex(burst_hex)
burst_sha256 = hashlib.sha256(raw_bytes).hexdigest()
audio = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float64)

f0, f1, corr, raw_f0, raw_f1 = recover_f0_f1(audio)

print(f"[+] Signal Analysis:")
print(f"    Raw burst length : {len(raw_bytes)} bytes")
print(f"    Burst SHA256     : {burst_sha256}")
print(f"    Raw Nelder-Mead  : f0={raw_f0}, f1={raw_f1}")
print(f"    Snapped (8 Hz)   : f0={f0}, f1={f1}")
print(f"    Check f0 % 8     : {f0 % 8} (expected 0)")
print(f"    Check (f1-4) % 8 : {(f1 - 4) % 8} (expected 0)")
print(f"    Hilbert Corr     : {corr:.2f}")

assert f0 % 8 == 0, f"f0 {f0} not divisible by 8"
assert (f1 - 4) % 8 == 0, f"f1 {f1} not 4 mod 8"

initial_state = (f0 - 800) // 8
terminal_state = (f1 - 3604) // 8

print(f"\n[+] Hypothesis Calculations:")
print(f"    f0              = {f0}")
print(f"    f1              = {f1}")
print(f"    initial_state   = ({f0} - 800) // 8 = {initial_state}")
print(f"    terminal_state  = ({f1} - 3604) // 8 = {terminal_state}")

assert 0 <= initial_state <= 255, f"initial_state {initial_state} out of uint8 range [0, 255]"
assert 0 <= terminal_state <= 255, f"terminal_state {terminal_state} out of uint8 range [0, 255]"

raw_register = bytes([terminal_state, initial_state])
payload = raw_register.hex()

print(f"    raw bytes (BE)  = {raw_register.hex(' ')} ({repr(raw_register)})")
print(f"    wire hex        = {payload}")

t_start = time.perf_counter()
print(f"\n[*] Sending wire payload: {payload}")
io.sendline(payload.encode('ascii'))

try:
    server_out = io.recvall(timeout=6.0)
    t_end = time.perf_counter()
    rtt_ms = (t_end - t_start) * 1000.0
    print(f"\n[+] Result Telemetry:")
    print(f"    Round-trip time: {rtt_ms:.2f} ms")
    print(f"    Bytes received : {len(server_out)} bytes")
    print(f"    Server raw     : {repr(server_out)}")
    if len(server_out) > 0:
        print(f"    [!] ADVANCED / SUCCESS: Server returned data:")
        print(server_out.decode(errors='replace'))
    else:
        print(f"    Status: EOF (0 bytes returned)")
except Exception as e:
    print(f"[-] Recv exception: {e}")

io.close()
