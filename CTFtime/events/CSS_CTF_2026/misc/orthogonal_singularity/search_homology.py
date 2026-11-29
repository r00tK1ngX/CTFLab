import json
import sympy as sp
import math

from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ



def gen(i):

    M=sp.eye(4)

    block=sp.Matrix([
        [1,-1],
        [1,0]
    ])

    idx=i-1

    for r in range(2):
        for c in range(2):
            M[idx+r,idx+c]=block[r,c]

    return M



# =====================
# BURAU GENERATORS
# =====================

gens={}

for i in range(1,4):

    gens[i]=gen(i)

    gens[-i]=gens[i].inv()



# =====================
# ANALYSIS
# =====================

def analyze(word):

    rho=sp.eye(4)


    for g in word:

        rho = rho * gens[int(g)]


    A = sp.eye(4)-rho


    snf = smith_normal_form(
        A,
        domain=ZZ
    )


    diag=[]

    for i in range(4):

        diag.append(
            abs(int(snf[i,i]))
        )


    torsion=[
        x for x in diag
        if x > 1
    ]


    return {

        "trace":
            int(rho.trace()),

        "det_I":
            abs(int(A.det())),

        "rank":
            int(A.rank()),

        "snf":
            diag,

        "torsion":
            math.prod(torsion)
            if torsion else 1

    }



# =====================
# LOAD JSON
# =====================

data=json.load(
    open("b4_samples.json")
)


samples=[
    item["b4"]
    for item in data
]



# =====================
# RUN
# =====================

for i,w in enumerate(samples):

    print("="*50)

    print("sample",i)

    print(w)

    print(analyze(w))
