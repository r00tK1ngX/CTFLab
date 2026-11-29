import sympy as sp


def analyze(word):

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


    inv={
    1:s1,
    2:s2,
    3:s3,
    }


    rho=sp.eye(3)


    for x in word:

        if x>0:
            rho=rho*inv[x]

        else:
            rho=rho*inv[-x].inv()


    print("================")
    print(word)

    print("rho")
    print(rho)


    I=sp.eye(3)


    print()

    print("trace")
    print(rho.trace())


    print("trace square")
    print((rho*rho).trace())


    print("det")
    print(rho.det())


    print("charpoly")

    print(rho.charpoly())


    M=I-rho


    print()

    print("I-rho")

    print(M)


    print("rank")
    print(M.rank())


    print("nullspace")

    print(M.nullspace())


    print("eigen")

    print(rho.eigenvals())


