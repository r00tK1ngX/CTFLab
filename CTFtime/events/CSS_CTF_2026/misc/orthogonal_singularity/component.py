word=[
-3,2,-3,3,-1,-2,2,-3,
-3,-1,3,1,-1,-1,-3,1
]


def perm_generator(g):
    p=[1,2,3,4]

    if g>0:
        i=g-1
        p[i],p[i+1]=p[i+1],p[i]

    else:
        i=-g-1
        p[i],p[i+1]=p[i+1],p[i]

    return p



def compose(a,b):
    return [
        a[b[i]-1]
        for i in range(4)
    ]


perm=[1,2,3,4]


for g in word:
    perm=compose(
        perm,
        perm_generator(g)
    )


print("perm =",perm)



visited=set()
cycles=[]


for i in range(1,5):

    if i not in visited:

        c=[]

        x=i

        while x not in visited:
            visited.add(x)
            c.append(x)
            x=perm[x-1]

        cycles.append(c)



print("cycles =",cycles)
print("components =",len(cycles))
