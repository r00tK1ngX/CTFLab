import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ
from itertools import combinations

b4 = [
-1,-3,-2,-2,-2,
3,-3,-2,1,2,1,3,-1,3,-1,1
]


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


inv_s1 = sp.Matrix([
[1,-1,0],
[0,1,0],
[0,0,1]
])

inv_s2 = sp.Matrix([
[1,0,0],
[1,1,-1],
[0,0,1]
])

inv_s3 = sp.Matrix([
[1,0,0],
[0,1,0],
[0,1,1]
])


gens={
1:s1,
-1:inv_s1,
2:s2,
-2:inv_s2,
3:s3,
-3:inv_s3
}


rho=sp.eye(3)

for g in b4:
    rho=rho*gens[g]


print("rho=")
print(rho)


trace=int(rho.trace())

print("\ntrace =",trace)
print("3-trace =",3-trace)


M=sp.eye(3)-rho

print("\nI-rho")
print(M)


print("\nrank =",M.rank())


snf=smith_normal_form(M,domain=ZZ)

print("\nSNF")
print(snf)


diag=[
abs(int(snf[i,i]))
for i in range(3)
]

print("\nSNF diag =",diag)


print("\nproduct =",sp.prod(diag))


# gcd minors
vals=[]

for rows in combinations(range(3),2):
    for cols in combinations(range(3),2):
        vals.append(abs(int(M.extract(rows,cols).det())))


import math

g=0

for x in vals:
    g=math.gcd(g,x)

print("\ngcd 2x2 minors =",g)
