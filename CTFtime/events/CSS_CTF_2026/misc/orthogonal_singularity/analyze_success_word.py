import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ
import math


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



word=[
-1,
-3,
-2,
-2,
-2,
3,
-3,
-2,
1,
2,
1,
3,
-1,
3,
-1,
1
]


rho=sp.eye(4)


for g in word:
    rho=rho*gens[g]


A=sp.eye(4)-rho


snf=smith_normal_form(
    A,
    domain=ZZ
)


diag=[
abs(int(snf[i,i]))
for i in range(4)
]


torsion=[
x for x in diag
if x>1
]


print("rho")
print(rho)

print()

print("trace =",rho.trace())

print("det(I-rho)=")
print(A.det())


print()

print("SNF")
print(snf)


print()

print("diag=",diag)

print(
"torsion=",
math.prod(torsion) if torsion else 1
)
