import json
import sympy as sp
from collections import Counter


samples=json.load(open("b4_samples.json"))


# Burau generators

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


inv_s1=s1.inv()
inv_s2=s2.inv()
inv_s3=s3.inv()


gens={
1:s1,
-1:inv_s1,
2:s2,
-2:inv_s2,
3:s3,
-3:inv_s3
}



def burau(word):

    M=sp.eye(3)

    for x in word:
        M=M*gens[x]

    return M



for idx,s in enumerate(samples):

    w=s["b4"]

    print("="*60)
    print("sample",idx)
    print(w)


    print(
        "sum:",
        sum(w)
    )


    print(
        "abs_sum:",
        sum(abs(x) for x in w)
    )


    print(
        "pos-neg:",
        sum(1 if x>0 else -1 for x in w)
    )


    M=burau(w)


    print(
        "trace:",
        M.trace()
    )


    I=sp.eye(3)-M


    print(
        "rank(I-rho):",
        I.rank()
    )


    print(
        "nullity:",
        3-I.rank()
    )


    print(
        "det:",
        M.det()
    )


