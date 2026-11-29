from collections import Counter

b = [-1,-3,-2,-2,-2,3,-3,-2,1,2,1,3,-1,3,-1,1]


def inv(b):

    c = Counter(b)

    print("counter")
    print(c)

    print()

    print("weighted")
    print(
        sum((i+1)*x for i,x in enumerate(b))
    )

    print(
        sum((i+1)*abs(x) for i,x in enumerate(b))
    )

    print()

    print("alternating")
    print(
        sum((-1)**i*x for i,x in enumerate(b))
    )

    print()

    print("pair")
    print(
        sum(b[i]*b[i+1] for i in range(len(b)-1))
    )


inv(b)
