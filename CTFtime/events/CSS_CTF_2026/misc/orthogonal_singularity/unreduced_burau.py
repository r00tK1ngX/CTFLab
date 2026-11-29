import sympy as sp


def gen(i):
    M = sp.eye(4)

    block = sp.Matrix([
        [1,-1],
        [1,0]
    ])

    idx=i-1

    for r in range(2):
        for c in range(2):
            M[idx+r,idx+c]=block[r,c]

    return M


def inverse(M):
    return M.inv()


gens={
1:gen(1),
2:gen(2),
3:gen(3)
}

for k,v in list(gens.items()):
    gens[-k]=v.inv()



word=[
-3,2,-3,3,-1,-2,2,-3,
-3,-1,3,1,-1,-1,-3,1
]


rho=sp.eye(4)

for g in word:
    rho=rho*gens[g]


print(rho)

print("trace=",rho.trace())

A=sp.eye(4)-rho

print("det(I-rho)=")
print(A.det())

print("rank=",A.rank())

print("SNF")

from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ

print(
smith_normal_form(A,domain=ZZ)
)
