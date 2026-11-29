#!/usr/bin/env python3

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy import ZZ


B4_GEN = [
    -1,-3,-2,-2,-2,3,-3,-2,
    1,2,1,3,-1,3,-1,1
]


# Reduced Burau candidates
s1 = sp.Matrix([
    [1,1,0],
    [0,1,0],
    [0,0,1]
])

s2 = sp.Matrix([
    [1,0,0],
    [-1,1,1],
    [0,0,1]
])

s3 = sp.Matrix([
    [1,0,0],
    [0,1,0],
    [0,-1,1]
])


gens = {
    1:s1,
    2:s2,
    3:s3,

    -1:s1.inv(),
    -2:s2.inv(),
    -3:s3.inv()
}


def compute(order="normal", transpose=False):

    rho = sp.eye(3)

    seq=B4_GEN

    if order=="reverse":
        seq=seq[::-1]


    for g in seq:
        rho = rho * gens[g]


    if transpose:
        rho=rho.T


    return rho



variants=[
    ("normal",False),
    ("normal",True),
    ("reverse",False),
    ("reverse",True),
]


for name,t in variants:

    rho=compute(name,t)

    print("="*50)
    print(name,t)

    print(rho)

    trace=int(rho.trace())

    print("trace =",trace)
    print("3-trace =",3-trace)

    I=sp.eye(3)-rho

    print("rank =",I.rank())

    print("nullity =",len(I.nullspace()))

    D=smith_normal_form(I,domain=ZZ)

    diag=[
        D[0,0],
        D[1,1],
        D[2,2]
    ]

    print("SNF =",diag)
