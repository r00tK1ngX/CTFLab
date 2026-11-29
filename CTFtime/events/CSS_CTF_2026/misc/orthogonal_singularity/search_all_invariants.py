import json
import sympy as sp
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


gens={}

for i in range(1,4):
    gens[i]=gen(i)
    gens[-i]=gens[i].inv()



def analyze(word):

    rho=sp.eye(4)

    for g in word:
        rho*=gens[g]


    I=sp.eye(4)

    A=I-rho


    snf=smith_normal_form(
        A,
        domain=ZZ
    )


    diag=[
        abs(int(snf[i,i]))
        for i in range(4)
    ]


    torsion=[
        x for x in diag if x>1
    ]


    return {

        "trace":
            int(rho.trace()),


        "trace_I":
            int((I-rho).trace()),


        "det":
            int(rho.det()),


        "det_I":
            abs(int(A.det())),


        "rank":
            int(A.rank()),


        "nullity":
            4-int(A.rank()),


        "snf":
            diag,


        "torsion":
            torsion,


        "torsion_product":
            __import__("math").prod(torsion)
            if torsion else 1
    }



data=json.load(
    open("b4_samples.json")
)


for idx,item in enumerate(data):

    w=item["b4"]

    print("="*60)
    print(idx)

    print(analyze(w))
