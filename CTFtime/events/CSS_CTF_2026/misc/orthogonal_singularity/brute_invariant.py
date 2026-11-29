import itertools


def invariants(gen):

    return {
        "sum":
            sum(gen),

        "abs_sum":
            sum(abs(x) for x in gen),

        "square_sum":
            sum(x*x for x in gen),

        "positive":
            sum(x for x in gen if x>0),

        "negative":
            sum(x for x in gen if x<0),

        "length":
            len(gen),

        "max":
            max(gen),

        "min":
            min(gen),

        "product":
            __import__("math").prod(gen),

    }


g=[
-1,-3,-2,-2,-2,3,-3,-2,1,2,1,3,-1,3,-1,1
]


for k,v in invariants(g).items():
    print(k,v)
