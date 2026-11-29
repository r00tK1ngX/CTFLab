import z3

def solve_circuit():
    s = z3.Solver()
    
    # 32 inputs: I00 .. I31
    I = [z3.Bool(f'I{i:02d}') for i in range(32)]
    
    # 32 merge gates m00..m1f
    # m_k = I_k XOR I_{(k+7)%32}
    m = [z3.Bool(f'm{k:02x}') for k in range(32)]
    for k in range(32):
        s.add(m[k] == z3.Xor(I[k], I[(k + 7) % 32]))
        
    # Helpers for gates
    def FLOW(a, b):
        return z3.And(a, b)
        
    def NEG(a):
        return z3.Not(a)
        
    def MERGE(a, b):
        return z3.Xor(a, b)
        
    def SHIFT_Y0(a, b):
        return z3.Or(a, b)
        
    def SHIFT_Y1(a, b):
        return z3.And(a, z3.Not(b))

    # --- Quadrant 1 ---
    # f00 = m18 AND m08
    f00 = FLOW(m[0x18], m[0x08])
    
    # s00: A=m10, B=m00, OUT=Y1
    s00_Y1 = SHIFT_Y1(m[0x10], m[0x00])
    
    # f01 = s00_Y1 AND f00
    f01 = FLOW(s00_Y1, f00)
    
    # f02 = m1c AND m0c
    f02 = FLOW(m[0x1c], m[0x0c])
    
    # s01: A=m14, B=m04, OUT=Y1
    s01_Y1 = SHIFT_Y1(m[0x14], m[0x04])
    
    # s02: A=s01_Y1, B=f02, OUT=Y1
    s02_Y1 = SHIFT_Y1(s01_Y1, f02)
    
    # m20 = s02_Y1 XOR s01_Y1
    m20 = MERGE(s02_Y1, s01_Y1)
    
    # f03 = f01 AND m20
    f03 = FLOW(f01, m20)
    
    # --- Quadrant 2 ---
    # f04 = m12 AND m02
    f04 = FLOW(m[0x12], m[0x02])
    
    # f05 = m1a AND m0a
    f05 = FLOW(m[0x1a], m[0x0a])
    
    # s03: A=f04, B=f05, OUT=Y1
    s03_Y1 = SHIFT_Y1(f04, f05)
    
    # m21 = s03_Y1 XOR f04
    m21 = MERGE(s03_Y1, f04)
    
    # s04: A=m16, B=m06, OUT=Y1
    s04_Y1 = SHIFT_Y1(m[0x16], m[0x06])
    
    # s05: A=m1e, B=m0e, OUT=Y1
    s05_Y1 = SHIFT_Y1(m[0x1e], m[0x0e])
    
    # f06 = s05_Y1 AND s04_Y1
    f06 = FLOW(s05_Y1, s04_Y1)
    
    # f07 = f06 AND m21
    f07 = FLOW(f06, m21)
    
    # f08 = f03 AND f07
    f08 = FLOW(f03, f07)
    
    # --- Quadrant 3 ---
    # f09 = m11 AND m01
    f09 = FLOW(m[0x11], m[0x01])
    n00 = NEG(f09)
    
    # f0a = m19 AND m09
    f0a = FLOW(m[0x19], m[0x09])
    n01 = NEG(f0a)
    
    # s06: A=n00, B=n01, OUT=Y0
    s06_Y0 = SHIFT_Y0(n00, n01)
    n02 = NEG(s06_Y0)
    
    # s07: A=m05, B=m15, OUT=Y0
    s07_Y0 = SHIFT_Y0(m[0x05], m[0x15])
    n03 = NEG(s07_Y0)
    
    # s08: A=m0d, B=m1d, OUT=Y0
    s08_Y0 = SHIFT_Y0(m[0x0d], m[0x1d])
    n04 = NEG(s08_Y0)
    
    # f0b = n04 AND n03
    f0b = FLOW(n04, n03)
    
    # f0c = f0b AND n02
    f0c = FLOW(f0b, n02)
    
    # --- Quadrant 4 ---
    # f0d = m13 AND m03
    f0d = FLOW(m[0x13], m[0x03])
    
    # s09: A=m1b, B=m0b, OUT=Y1
    s09_Y1 = SHIFT_Y1(m[0x1b], m[0x0b])
    
    # f0e = s09_Y1 AND f0d
    f0e = FLOW(s09_Y1, f0d)
    
    # s0a: A=m07, B=m17, OUT=Y0
    s0a_Y0 = SHIFT_Y0(m[0x07], m[0x17])
    n05 = NEG(s0a_Y0)
    
    # s0b: A=m1f, B=m0f, OUT=Y1
    s0b_Y1 = SHIFT_Y1(m[0x1f], m[0x0f])
    
    # s0c: A=n05, B=s0b_Y1, OUT=Y1
    s0c_Y1 = SHIFT_Y1(n05, s0b_Y1)
    
    # m22 = s0c_Y1 XOR n05
    m22 = MERGE(s0c_Y1, n05)
    
    # f0f = m22 AND f0e
    f0f = FLOW(m22, f0e)
    
    # --- Central Tree ---
    # f10 = f0f AND f0c
    f10 = FLOW(f0f, f0c)
    
    # f11 = f08 AND f10
    f11 = FLOW(f08, f10)
    
    # f12 = I01 AND I03
    f12 = FLOW(I[1], I[3])
    
    # f13 = f11 AND f12 -> OVERRIDE
    OVERRIDE = FLOW(f11, f12)
    
    s.add(OVERRIDE == True)
    
    print('Checking satisfiability...')
    res = s.check()
    print('Result:', res)
    if res == z3.sat:
        model = s.model()
        bits = [1 if z3.is_true(model[I[i]]) else 0 for i in range(32)]
        flag_content = ''.join(str(b) for b in bits)
        flag = f'CSSCTF{{{flag_content}}}'
        print('Bits:', bits)
        print('Flag content:', flag_content)
        print('FLAG:', flag)
        
        # Check uniqueness
        s.add(z3.Or([I[i] != model[I[i]] for i in range(32)]))
        res2 = s.check()
        print('Second solution exists?', res2)
        return flag
    else:
        print('Unsatisfiable! Checking unsat core...')

if __name__ == '__main__':
    solve_circuit()
