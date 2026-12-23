"""Kicker and Max themselves, built by their own scripts in ramp-tower and speaker-tower. Nothing is written there.
She brings the ramp, both legs, her tail, her head and the kid. He brings his head. They share the tracksuit in between."""
import os
import sys
import types

from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../../..'); MAPS = HERE + '/maps'
OWN = ('kit', 'tiles', 'sheet', 'tiers', 'moves', 'ramp', 'save', 'stage', 'upgrades')
BIG = 1.35                                                   # everything of Kicker, ramp included, against her own tower
HER_HEAD = 1.60                                              # her head once more, against her body (it is 1.28 on her own tower)
HER_NECK = V((-2.42, 0, 1.55))                               # how far her head moves away from the middle and up, before BIG
HIS_HEAD = 1.24; HIS_NECK = V((3.35, .10, 17.75))            # his head in metres, and where the bottom of his neck is


class Memory(dict):
    """Where a part was when its own tower was built. The part itself may be moved or thrown away afterwards."""
    def __init__(self, o): super().__init__({k: o[k] for k in o.keys()}); self.matrix_basis = o.matrix_basis.copy(); self.location = o.location.copy(); self.rotation_quaternion = o.rotation_quaternion.copy()


def swap(code, *pairs):
    for a, b in pairs:
        assert a in code, a[:60]
        code = code.replace(a, b)
    return code


class folder:
    """Both towers call their files kit.py, moves.py and so on, so each one gets its own turn."""
    def __init__(self, path): self.path = path

    def __enter__(self): forget(); sys.path.insert(0, self.path); self.cwd = os.getcwd(); os.chdir(self.path)

    def __exit__(self, *a): os.chdir(self.cwd); sys.path[:] = [p for p in sys.path if os.path.abspath(p) != self.path]; forget()


def forget():
    for n in OWN: sys.modules.pop(n, None)


# the tracksuit from the waist up: one belly, very wide shoulders and two necks, in Kicker's own metres
JACKET = """
WAIST=V((0,.05,9.35))
soft([((0,-.05,9.95),(2.05,1.66,1.10)),((0,.02,11.1),(2.75,1.50,1.25)),((0,.05,12.05),(3.55,1.38,.95)),((1.6,.08,12.1),(3.75,.08,11.95),1.05,.92),((-1.6,.08,12.1),(-3.75,.08,11.95),1.05,.92),((-2.42,.05,12.4),(-2.42,.02,14.0),1.12,.80),((2.42,.05,12.4),(2.48,.05,12.95),1.15,1.0)],cloth,.25,4)
for z,rr_,m in((9.20,.16,navy),(9.43,.09,cream)):pipe([(2.14*cos(a),1.74*sin(a),z) for a in[tau*i/32 for i in range(32)]],rr_,m,8,True)
for x,zs in((-2.42,(13.62,13.80,13.98)),(2.48,(12.86,13.02,13.18))):
 for z,m,r_ in zip(zs,(navy,cream,navy),(.90,.88,.84)):ring((x,.03,z),Z,r_+(.12 if x>0 else .20),.15,m,24,7)
soft([((0,-1.20,9.80),(2.08,1.42,1.02)),((0,-1.65,9.45),(1.70,1.15,.72))],limedark,.27,4)
PK=V((0,-1.30,10.50));pipe([PK+V((1.92*cos(a),1.34*sin(a),.16*cos(a)**2)) for a in[pi*.96+pi*1.08*i/26 for i in range(27)]],.19,cream,9);ball(PK-Z*.10,(1.86,1.28,.14),rub,24,4)
done('KK_Torso',WAIST,'KK_Hips')
"""
# the kid's arms: both hold the axle of the flip board in front of the pouch
KID_ARMS = """
for s,n in((1,'L'),(-1,'R')):
 a=V((s*.34,-1.62,10.72));b=BOARD+V((s*.92,.02,0));pipe(catmull([a,a.lerp(b,.45)+V((s*.34,-.02,.10)),b],4),smooth1([.17,.16,.12],4),teal,10);ball(b,.17,fur,10,6);done('KK_Kid_Arm_'+n,a,'KK_Kid')
"""


def kicker():
    src = ART + '/ramp-tower/source'
    with folder(src):
        import kit
        kit.SRC = MAPS                      # her two maps are only packed in ramp-tower.blend, maps.py takes them out
        g = {'__name__': 'kicker', '__file__': src + '/build.py'}
        exec('from kit import *', g); kit.MATS.clear(); kit.materials(); kit.start(); code = open('kicker.py', encoding='utf8').read()
        a, b, c, d = (code.index('# ---- ' + k) for k in ('jacket', 'head', 'arms.', 'the kid')); e = code.index('SL=V((.78')
        head = swap(code[b:c], ("band(.90,.96,.38,orange,.06);band(.90,.975,.12,cream,.075);q=HEAD+V((0,-1.02,1.10));rod(q,q+V((0,-.13,.03)),.36,navy,24,.03);sticker(q+V((0,-.137,.031)),V((0,-1,.22)),.66,.66,badge,True)", ''), ('KK_Headband', 'KK_Fringe'))
        legs = swap(code[:a], ("sneaker(c,5.2,1.74,1.72,navy,rub,yellow,s,bow=s)", "sneaker(c,5.2,1.74,1.72,*((white,orange,gold) if s>0 else (navy,rub,yellow)),s,bow=s)"))      # his shoe has the colours of his own platform shoes
        code = legs + JACKET + 'HS=%r;HSH=V(%r)\n' % (HER_HEAD, tuple(HER_NECK)) + head + 'POSE={}\n' + code[d:e] + 'BOARD=V((0,-2.72,10.02))\n' + KID_ARMS + 'bigger(None,1)\n'
        solid = open('solid.py', encoding='utf8').read(); cut = solid.index("hull([(x,y,z) for x in(-2.1"); solid = swap(solid[:cut], (";ground('springy','S1_Col_Ramp')", '')) + solid[solid.index("hull([(x,y,z) for x,y in((5.35"):]
        for name, text in (('kicker', code), ('solid', solid)): exec(compile(text, name, 'exec'), g)
        return g


def kit(tiles, P, alias={}):
    """Max's mesh helpers once more, this time painting on the coaches' own map. All kits put their parts into the same list P."""
    forget(); sys.modules['tiles'] = tiles; path = list(sys.path); m = types.ModuleType('coach_kit'); m.__file__ = ART + '/speaker-tower/source/kit.py'
    exec(compile(open(m.__file__, encoding='utf8').read(), m.__file__, 'exec'), m.__dict__); sys.path[:] = path; forget(); m.P = P
    m.REG = {**m.REG, **{a: m.REG[b] for a, b in alias.items()}}; return m


def figure(k):
    """all functions of figure.py with this kit's paint"""
    g = {'__name__': 'figure'}; g.update({a: b for a, b in k.__dict__.items() if not a.startswith('__')})
    exec(compile(open(ART + '/speaker-tower/source/figure.py', encoding='utf8').read(), 'figure.py', 'exec'), g); return g


def max_head(P):
    """his head, exactly as it is. Only the hair sits a little higher, to make room for the sweatband"""
    src = ART + '/speaker-tower/source'
    with folder(src):
        import kit as own
        from mathutils import Matrix
        own.P = P; own.MATS.clear(); own.materials(); own.start(); a = figure(own); N = a['NECK']
        own.G.XF = Matrix.Translation(HIS_NECK) @ Matrix.Scale(HIS_HEAD, 4) @ Matrix.Translation(-N)
        a['head'](); a['conepart']('MV_Cone', a['MOUTH'] + a['F'] * .52, 1.0, 'cone', 'gold', 'MV_Head'); a['eyes']('MV_', parent='MV_Head'); a['hair']('MV_Hair', .42); own.G.XF = None
        return a
