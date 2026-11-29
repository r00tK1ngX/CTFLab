import subprocess
import ast
import re
import json
from pwn import *
from stage3_client import solve_pow, recover_f0_f1_fast, BASE0, BASE1


HOST="34.116.80.78"
PORT=7878


samples=[]


for i in range(20):

    print("[+] SESSION",i)

    io=remote(HOST,PORT)

    line=io.recvline().decode()

    nonce=solve_pow(line)

    io.recvuntil(b"nonce> ")
    io.sendline(nonce.encode())


    resp=io.recvuntil(b"f_bounds [hex]> ")

    burst_hex=resp.split(
        b'--- EMISSION BURST ---\n'
    )[1].split(
        b'\n--- END BURST ---'
    )[0]


    raw=bytes.fromhex(
        burst_hex.decode()
    )


    import numpy as np

    audio=np.frombuffer(
        raw,
        dtype=np.int16
    ).astype(float)


    f0,f1,corr=recover_f0_f1_fast(audio)


    s0=(f0-BASE0)//8
    s1=(f1-BASE1)//8


    payload=bytes(
        [s1,s0]
    ).hex()


    io.sendline(payload.encode())


    banner=io.recvuntil(
        b"homology_invariant> "
    ).decode()


    m=re.search(
        r"B4_GEN:\s*(\[.*\])",
        banner
    )


    if m:

        b4=ast.literal_eval(
            m.group(1)
        )


        print(b4)

        samples.append(
            {
            "b4":b4
            }
        )


    io.close()



with open(
    "b4_samples.json",
    "w"
) as f:

    json.dump(
        samples,
        f,
        indent=2
    )
