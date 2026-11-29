import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ


word=[
-1,-3,-2,-2,-2,
3,-3,-2,
1,2,1,3,
-1,3,-1,1
]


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



rho=sp.eye(4)


for g in word:
    rho=rho*gens[g]


print("rho")
print(rho)


print("\n======== BASIC ========")

print("trace =",rho.trace())
print("det =",rho.det())


I=sp.eye(4)

A=I-rho


print("\nI-rho")
print(A)


print("\nrank =",A.rank())


print("\nnullity =",4-A.rank())


print("\ndet(I-rho)=")
print(A.det())



print("\n======== SNF ========")


S=smith_normal_form(
    A,
    domain=ZZ
)


print(S)


diag=[]

for i in range(4):
    diag.append(abs(int(S[i,i])))


print("diag =",diag)



print("\n======== MINORS ========")


for k in range(1,5):

    minors=[]

    rows=list(range(4))
    cols=list(range(4))


    import itertools

    for r in itertools.combinations(rows,k):
        for c in itertools.combinations(cols,k):

            m=A.extract(r,c).det()

            minors.append(abs(int(m)))


    g=0

    import math

    for x in minors:
        g=math.gcd(g,x)


    print(
        k,
        "minor gcd=",
        g
    )
