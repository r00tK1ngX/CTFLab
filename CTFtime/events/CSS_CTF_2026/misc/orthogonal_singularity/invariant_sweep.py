from itertools import *

b=[
-1,-3,-2,-2,-2,3,-3,-2,1,2,1,3,-1,3,-1,1
]


tests={}

tests["sum"]=sum(b)

tests["abs"]=sum(abs(x) for x in b)

tests["sq"]=sum(x*x for x in b)

tests["cube"]=sum(x**3 for x in b)

tests["len"]=len(b)

tests["pos"]=sum(x>0 for x in b)

tests["neg"]=sum(x<0 for x in b)

tests["pos_sum"]=sum(x for x in b if x>0)

tests["neg_sum"]=sum(x for x in b if x<0)

tests["alt"]=sum((-1)**i*x for i,x in enumerate(b))

tests["weighted"]=sum((i+1)*x for i,x in enumerate(b))

tests["reverse_weighted"]=sum((16-i)*x for i,x in enumerate(b))


for k,v in tests.items():
    print(k,v)
