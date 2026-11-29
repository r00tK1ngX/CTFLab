#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TIMMY ON WHEELS - l3m0nCTF / REV / id 128 / K4n1sh / "The Final Leap"

Giải tĩnh, không cần chạy game (Unity 6 IL2CPP):
 1. Scene (level0) có FlagZone gắn trên GameObject "ramp (2)"; flag KHÔNG phải hằng số
    mà được sinh lúc va chạm: SpringMath.Settle(curve, A, B, Salt).
       A   = (int)(FlagZone.transform.position.y * 100)      -> WORLD y (cha là "level"!)
       B   = (int)(_ramp.eulerAngles.z * 500 / 3)            -> Transform "ramp"
       Salt= (uint)(_suspension.suspension.frequency * 2000) -> WheelJoint2D trên "Frame"
 2. Settle() = xorshift32 stream XOR với curve:
       seed  = A*73856093 ^ B*19349663
       state = seed ^ Salt   (nếu seed == Salt thì state = 0x9E3779B9)
       mỗi byte: state ^= state<<13; state ^= state>>17; state ^= state<<5; out = (state&0xFF) ^ curve[i]
 3. FlagZone chọn 1 trong 3 curve (chống cheat):
       slip > 1            -> F0 (20 byte)  "th4t_w4s_0n3_b1g_h0p"
       gravity.y > -9.8    -> F1 (31 byte)  "n1c3_try_but_gr4v1ty_n3v3r_l13s"
       còn lại (chơi thật) -> F2 (28 byte)  "gr4v1ty_1s_ju5t_4_sugg3st10n"  <-- FLAG

Chạy: /usr/bin/python3 solve.py   (cần UnityPy để đọc scene; nếu thiếu thì dùng hằng đã đo)
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "src" / "Timmy_on_wheels" / "Sad_wheels_Data"

# --- 3 curve nhúng trong <PrivateImplementationDetails> (dump từ GameAssembly.dll) ---
CURVES = {
    "F2": bytes([0x98, 0x6D, 0x12, 0xDD, 0xDF, 0xCB, 0x41, 0x61, 0x95, 0xDC, 0xEE, 0x4B,
                 0x38, 0xC5, 0x9A, 0x1E, 0x20, 0x5E, 0x52, 0x58, 0x2C, 0x49, 0x2F, 0xDA,
                 0x40, 0x3F, 0xEC, 0x14]),
    "F0": bytes([0x8B, 0x77, 0x12, 0xDF, 0xB1, 0xC8, 0x0C, 0x4D, 0xFB, 0x9F, 0xDF, 0x12,
                 0x12, 0x92, 0xDF, 0x26, 0x4B, 0x69, 0x11, 0x5D]),
    "F1": bytes([0x91, 0x2E, 0x45, 0x98, 0xB1, 0xCB, 0x4A, 0x47, 0xFB, 0xCD, 0xC4, 0x55,
                 0x12, 0x97, 0x9C, 0x75, 0x62, 0x30, 0x55, 0x54, 0x14, 0x40, 0x2F, 0xDF,
                 0x07, 0x7C, 0x83, 0x16, 0xB2, 0x36, 0x38]),
}

M32 = 0xFFFFFFFF


def settle(curve: bytes, height: int, angle: int, stiffness: int) -> bytes:
    """Bản port chính xác của SpringMath.Settle (int32 wrap, shr logic như 'shr edx,11h')."""
    seed = ((height * 73856093) & M32) ^ ((angle * 19349663) & M32)
    state = (seed ^ (stiffness & M32)) & M32
    if seed == (stiffness & M32):
        state = 0x9E3779B9
    out = bytearray()
    for c in curve:
        state ^= (state << 13) & M32
        state = (state ^ (state >> 17)) & M32
        state ^= (state << 5) & M32
        out.append(((state & 0xFF) ^ c) & 0xFF)
    return bytes(out)


# ----------------------------------------------------------------- scene -> A, B, Salt
def scene_params():
    """Đọc level0 + globalgamemanagers.assets để suy ra (A, B, Salt) đúng như runtime."""
    import UnityPy

    def load(name):
        return UnityPy.load(str(DATA / name))

    scripts = {}
    for o in load("globalgamemanagers.assets").objects:
        if o.type.name == "MonoScript":
            d = o.read()
            scripts[d.m_ClassName] = o.path_id
    want = scripts["FlagZone"]

    env = load("level0")
    gos, trs, mbs = {}, {}, {}
    for o in env.objects:
        if o.type.name == "GameObject":
            gos[o.path_id] = o.read().m_Name
        elif o.type.name == "Transform":
            trs[o.path_id] = o.read()
        elif o.type.name == "MonoBehaviour":
            mbs[o.path_id] = o.get_raw_data()

    zone = None
    go2tr = {}
    for pid, d in trs.items():
        if d.m_GameObject:
            go2tr[d.m_GameObject.path_id] = pid
    for pid, raw in mbs.items():
        gof, gop = struct.unpack_from("<iq", raw, 0)
        sf, sp = struct.unpack_from("<iq", raw, 16)
        if sp == want:
            # sau m_Name (string) là 2 PPtr: _ramp, _suspension
            off = 28
            n = struct.unpack_from("<i", raw, off)[0]
            off += 4 + n
            rf, rp = struct.unpack_from("<iq", raw, off)
            sf2, sp2 = struct.unpack_from("<iq", raw, off + 12)
            zone = dict(go=gop, ramp=rp, susp=sp2)
            break
    assert zone, "không thấy MonoBehaviour FlagZone"

    # world transform (mọi object trong 'level' scene đều là con của "level")
    def local(pid):
        d = trs[pid]
        q = d.m_LocalRotation
        return (d.m_LocalPosition.x, d.m_LocalPosition.y), (q.x, q.y, q.z, q.w), \
               (d.m_LocalScale.x, d.m_LocalScale.y), (d.m_Father.path_id if d.m_Father else None)

    def world(pid):
        (px, py), q, _, father = local(pid)
        while father and father in trs:
            (fx, fy), fq, fs, father2 = local(father)
            x, y, z, w = fq
            px, py = px * fs[0], py * fs[1]
            vx = px * (1 - 2 * (y * y + z * z)) + py * (2 * (x * y - z * w))
            vy = px * (2 * (x * y + z * w)) + py * (1 - 2 * (x * x + z * z))
            px, py = vx + fx, vy + fy
            father = father2
        return px, py, q

    zx, zy, _ = world(go2tr[zone["go"]])              # FlagZone.transform.position
    _, _, rq = world(zone["ramp"])                    # _ramp.eulerAngles.z
    import math
    import struct as _s

    def f32(x):
        return _s.unpack("<f", _s.pack("<f", x))[0]

    num = f32(2 * ((rq[0] * rq[1]) + (rq[3] * rq[2])))
    den = f32((rq[3] * rq[3]) + (rq[0] * rq[0]) - (rq[1] * rq[1]) - (rq[2] * rq[2]))
    ez = round(math.degrees(math.atan2(num, den)), 3)   # scene được tác giả đặt 15.0 độ;
    B = int(f32(f32(ez * 500.0) / 3.0))                 # quaternion chỉ lưu xấp xỉ float32
    # WheelJoint2D.suspension.m_Frequency
    freq = None
    for o in env.objects:
        if o.type.name == "WheelJoint2D" and o.path_id == zone["susp"]:
            freq = o.read().m_Suspension.m_Frequency
    A = int(f32(zy) * f32(100.0))
    Salt = int(f32(freq) * f32(2000.0))
    return A, B, Salt, zy, freq


def main() -> int:
    try:
        A, B, Salt, zy, freq = scene_params()
        print("[*] scene: FlagZone.worldY=%.4f  suspension.frequency=%.1f" % (zy, freq))
    except Exception as e:                                    # UnityPy thiếu -> hằng đã đo
        print("[!] không đọc được scene (%s), dùng hằng đã đo: A=300 B=2500 Salt=10000" % e)
        A, B, Salt = 300, 2500, 10000

    print("[*] A=(int)(y*100)=%d   B=(int)(eulerZ*500/3)=%d   Salt=(uint)(freq*2000)=%d"
          % (A, B, Salt))

    def printable(b):
        return all(32 <= c < 127 for c in b)

    # eulerAngles của Unity làm tròn khác nhau ở bit cuối -> tự kiểm chứng bằng output ASCII
    if not printable(settle(CURVES["F2"], A, B, Salt)):
        for dB in (-1, 1, -2, 2, -3, 3):
            if printable(settle(CURVES["F2"], A, B + dB, Salt)):
                print("[*] hiệu chỉnh làm tròn euler: B %d -> %d" % (B, B + dB))
                B += dB
                break

    for name, curve in (("F0 (slip>1)", CURVES["F0"]),
                        ("F1 (gravity sửa)", CURVES["F1"]),
                        ("F2 (chơi thật)", CURVES["F2"])):
        s = settle(curve, A, B, Salt).decode("utf-8", "replace")
        print("  %-18s %r" % (name, s))

    flag = "L3m0n{%s}" % settle(CURVES["F2"], A, B, Salt).decode()
    print("[FLAG]", flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
