#!/usr/bin/env python3

from pwn import *
import subprocess
import re
import numpy as np
from scipy.signal import chirp, hilbert
from scipy.optimize import minimize


HOST="34.116.80.78"
PORT=7878


BASE0=800
BASE1=3500



def solve_pow(line):

    prefix=line.split(
        "SHA256("
    )[1].split(
        "+"
    )[0].strip()

    bits=int(
        line.split(">=")[1]
    )

    return subprocess.check_output(
        [
        "./pow_solver",
        prefix,
        str(bits)
        ]
    ).strip()



def recover(audio):

    fs=16000

    t=np.linspace(
        0,
        1,
        len(audio),
        endpoint=False
    )


    analytic=hilbert(audio)


    def loss(p):

        s=chirp(
            t,
            f0=p[0],
            f1=p[1],
            t1=1,
            method="quadratic"
        )

        return -abs(
            np.dot(
                analytic,
                s
            )
        )


    res=minimize(
        loss,
        [
        2000,
        4000
        ],
        method="Nelder-Mead"
    )


    f0,f1=res.x


    f0=int(
        round(f0/8)*8
    )

    f1=int(
        round((f1-4)/8)*8+4
    )


    return f0,f1




io=remote(
    HOST,
    PORT
)


# POW

line=io.recvline().decode()

nonce=solve_pow(line)


io.recvuntil(
    b"nonce> "
)

io.sendline(
    nonce
)



# BURST

data=io.recvuntil(
    b"f_bounds [hex]> "
)


burst=data.split(
b"--- EMISSION BURST ---\n"
)[1].split(
b"\n--- END BURST ---"
)[0]


audio=np.frombuffer(
bytes.fromhex(
burst.decode()
),
dtype=np.int16
)


f0,f1=recover(audio)


print(
"[+]",
f0,
f1
)


s0=(f0-BASE0)//8
s1=(f1-BASE1)//8


payload=bytes(
[
s1,
s0
]
).hex()


print(
"[+] payload",
payload
)


io.sendline(
payload.encode()
)



# READ B4

resp=io.recvuntil(
b"homology_invariant>"
)


print(
resp.decode()
)



# SEND HOMOLOGY


io.sendline(
b"8"
)


print(
io.recvall().decode()
)
