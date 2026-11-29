import sympy as sp
from itertools import combinations

rho = sp.Matrix([
[-40,-63,41],
[139,217,-139],
[58,90,-57]
])


M=sp.eye(3)-rho


print(M)

vals=[]

for rows in combinations(range(3),2):
    for cols in combinations(range(3),2):
        x=M.extract(rows,cols).det()
        vals.append(abs(int(x)))

print(vals)

from math import gcd
from functools import reduce

print("gcd =", reduce(gcd,vals))
print("max =",max(vals))
print("sum =",sum(vals))
