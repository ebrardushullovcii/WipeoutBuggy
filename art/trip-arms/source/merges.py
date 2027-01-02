"""The icons of the twelve merges only Road Trip has: python merges.py [name ...], then python finish.py [name ...], which puts the gold seal of every super weapon behind them."""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *

I = {}


def icon(name, az=25, el=12):
    def keep(make): I[name] = (make, az, el); return make
    return keep


def high(obs): return max((o.matrix_world @ v.co).z for o in obs for v in o.data.vertices)


def popcorn(x, y, z, r, seed=0):
    d = random.Random(seed); out = ball((x, y, z), r * .62, 'ffd65a', .5)
    for k in range(6): a = k * 1.05 + d.random(); out += ball((x + math.cos(a) * r * .6, y - r * .25 * d.random(), z + math.sin(a) * r * .6), r * (.5 + .2 * d.random()), 'fff3cf', .5)
    return out


def glass(obs, colour, mix=.72):
    """Everything in one pale colour, for ghosts: the paint stays readable through it."""
    for o in obs:
        for i, m in enumerate(o.data.materials):
            if not m: continue
            n = m.copy(); o.data.materials[i] = n
            for b in [x for x in n.node_tree.nodes if x.type == 'BSDF_PRINCIPLED']:
                e = b.inputs['Emission Color'] if 'Emission Color' in b.inputs else b.inputs['Emission']; c = [int(colour[q:q + 2], 16) / 255 for q in (0, 2, 4)]
                e.default_value = (*[x ** 2.2 for x in c], 1); b.inputs['Emission Strength'].default_value = mix
    return obs


@icon('moving-house', 16, 8)
def house():
    top = (0, .3, 4.5); rope = lambda p: tube([top, tuple((a + b) / 2 for a, b in zip(top, p)), p], .06, 'ffb92a')
    return (tube([(0, .3, 0), (0, .3, 4.7)], .14, 'dc3b35', smooth=False) + ball(top, .34, 'ffc21c')
            + model('burps', 'Sofa_LOD0', (.1, -1.1, .2), (0, 10, 6), 1.) + eyes((-.42, -1.45, 1.75), .38, look=(.4, -.5), brow=-16, up=(.17, 0, 1)) + rope((-1.2, -1., 1.6)) + rope((1.4, -1., 1.2))
            + model('burps', 'Fridge_LOD0', (-2.15, .6, 1.5), (0, 28, 20), .85) + rope((-1.5, .6, 3.2)) + model('burps', 'LeftBoot_LOD0', (2.1, .6, 1.5), (0, -30, -20), .85) + rope((1.5, .6, 3.1)))


@icon('conference-call', 0, 12)
def conference():
    out = []
    for x, y, t in ((-1.85, .9, 13), (1.85, .9, -13)): out += model('burps', 'TelephoneBox_LOD0', (x, y, 0), (0, t, 0), .92)
    out += model('burps', 'TelephoneBox_LOD0', (0, 0, 0), size=1.08) + eyes((0, -1.05, 2.5), .44, look=(0, -.35), brow=20)
    out += coil((-.5, -1.1, 1.0), (-2.2, -.5, .75), 7, .17, .06, 'ffc21c', .45) + coil((.5, -1.1, 1.0), (2.2, -.5, .75), 7, .17, .06, 'ffc21c', .45)
    return out + handset((-2.1, -.8, 1.35), .95, (0, 24, 0), 'ffb92a') + handset((2.1, -.8, 1.35), .95, (0, -24, 0), 'ffb92a')


@icon('pyramid-scheme', 8, 6)
def pyramid():
    s = model('bank', 'X_Shark', size=1.); k = 1.9 / high(s); out = []
    for o in s: bpy.data.objects.remove(o)
    for x in (-1.5, 0, 1.5): out += model('bank', 'X_Sack', (x, 0, 0), (0, 0, x * 14), 1.)
    w = max((o.matrix_world @ v.co).z for o in out for v in o.data.vertices)
    for x in (-.75, .75): out += model('bank', 'X_Sack', (x, .05, w * .78), (0, 0, x * 20), 1.)
    return out + model('bank', 'X_Shark', (0, .0, w * 1.28), (0, 0, 22), k * 1.3)


@icon('wild-goose-chase', 16, 8)
def chase():
    g = model('goose', 'GooseMarshal'); h = high(g)
    for o in g: o.matrix_world = Matrix.LocRotScale(V((0, -.5 * h, 0)), Euler((rad(-14), 0, 0)), V((1, 1, 1)))
    return g + model('goose', 'GooseMarshal', (-.62 * h, .35 * h, .12 * h), (-14, 0, 8), .78) + model('goose', 'GooseMarshal', (.66 * h, .35 * h, .12 * h), (-14, 0, -8), .78)


@icon('garage-sale', 10, 8)
def garage():
    out = []
    for k in range(7):
        z = .25 + k * .55; r = .35 + k * .3; out += tube([(r * math.cos(a) + .12 * math.sin(k * 2.), r * math.sin(a) * .8, z + .32 * a / math.tau) for a in [q * math.tau / 20 for q in range(23)]], .15 + .022 * k, ('8fd8d2', 'eafbf7', '5fc4c0')[k % 3])
    return (out + eyes((.0, -1.45, 2.35), .46, look=(.3, -.3), brow=22) + model('burps', 'Fridge_LOD0', (-2.2, -.2, 2.3), (0, -30, 15), .72) + model('burps', 'LeftBoot_LOD0', (2.1, -.3, 1.3), (0, 28, 20), .78)
            + model('burps', 'Bathtub_LOD0', (1.5, .2, 3.7), (10, -24, 30), .62) + model('burps', 'WeedyChest_LOD0', (-1.5, -.5, .4), (0, 22, 10), .72))


@icon('blockbuster', 10, 6)
def buster():
    out = model('corn', 'HotEar', turn=(0, 8, 0)); z = high(out); d = random.Random(4)
    for k in range(17):
        a = -.55 + k * (math.pi + 1.1) / 16; r = (.5 if k % 2 else .72) * z * .8; out += popcorn(math.cos(a) * r, .14 * z if k % 2 else -.1 * z, z * .58 + math.sin(a) * r * .85, z * (.12 if k % 2 else .095), k)
    return out


@icon('bathtub-regatta', 30, 12)
def regatta():
    out = []
    for x, y, t in ((-1.25, .9, 6), (1.15, -.5, -8)):
        out += model('burps', 'Bathtub_LOD0', (x, y, 1.5), (-16, t, 0), 1.05) + eyes((x, y - 1.3, 2.75), .38, (0, -1, -.1), look=(.4, 0), brow=20)
    for k, (c, r) in enumerate((('1f9fd0', .5), ('46c3e6', .42), ('dff8ff', .26))):
        out += tube([(x / 2, 1.3 - k * .95 - .5 * math.sin(x * .8), .55 + .28 * math.sin(x * 1.3 + k * 1.1) - k * .12) for x in range(-6, 7)], r, c)
    return out


@icon('night-bus', 36, 9)
def night():
    b = glass(model('norbert', 'Bus_Double'), '58b9ff', .42); z = high(b); P = [o.matrix_world @ v.co for o in b for v in o.data.vertices]; x0, x1, y0 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P)
    return b + ball((x0 - .05 * z, .25 * z, 1.0 * z), .42 * z, 'ffe48a', .6) + eyes(((x0 + x1) / 2, y0 - .02 * z, z * .47), .2 * z, look=(.2, -.2), brow=-14)


@icon('swiss-cheese', 22, 20)
def cheese():
    me = bpy.data.meshes.new('cheese'); P = [(-1.9, .9, 0), (1.9, .9, 0), (0, -1.9, 0), (-1.9, .9, 1.35), (1.9, .9, 1.35), (0, -1.9, 1.35)]
    me.from_pydata(P, [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4)]); o = bpy.data.objects.new('cheese', me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(paint('ffc12b', .45)); b = o.modifiers.new('b', 'BEVEL'); b.width = .16; b.segments = 5
    out = [o]
    for x, y, z, r, n in ((.55, -1.0, .8, .3, 1), (1.25, .25, .5, .24, 1), (1.05, -.1, 1.02, .16, 1), (-.7, -.8, .55, .27, -1), (-1.3, .1, .9, .22, -1)):
        out += ball((x + n * .05, y - .03, z), (r, .09, r), 'b8660c', .6, (0, 0, n * 56))
    for x, y, r in ((.75, .35, .26), (-.95, .45, .2)): out += ball((x, y, 1.36), (r, r, .05), 'b8660c', .6)
    return out + ball((-.05, -.25, 1.36), (.62, .62, .06), '8a4508', .6) + model('mice', 'CraterMouse', (-.05, -.25, 1.05), size=.95, clip='Mouse_Idle', frame=5)


@icon('grand-finale', 20, 8)
def finale():
    out = model('burps', 'Piano_LOD0', turn=(0, -8, 0)) + eyes((.22, -.62, 1.72), .36, look=(0, .8), brow=-18, up=(-.14, 0, 1)); d = ball((.35, -.2, 3.45), .95, '24384c', .2)
    for i in range(9):
        for k in range(18):
            a, b = (i + .5) / 9 * math.pi - math.pi / 2, k / 18 * math.tau + i * .17
            n = V((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)))
            if n.y > .3: continue
            bpy.ops.mesh.primitive_cube_add(size=1, location=V((.35, -.2, 3.45)) + n * .95); o = bpy.context.object; o.scale = (.27 * max(math.cos(a), .25), .27, .09); o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
            o.data.materials.append(paint(('ff4f9a', 'ffc21c', '3fdcd2', 'f4fbff', 'a66bff')[(i * 3 + k * 2) % 5], .15)); d.append(o)
    return out + d + tube([(.35, -.2, 4.3), (.35, -.2, 4.75)], .07, 'ffc21c')


@icon('couch-potato', 18, 9)
def potato():
    c = model('corn', 'HotEar'); k = 2.5 / high(c)
    for o in c: bpy.data.objects.remove(o)
    return (model('burps', 'Sofa_LOD0', turn=(0, -4, 0), size=1.1) + model('corn', 'HotEar', (-.1, -.45, .75), (-8, -6, 0), k) + popcorn(1.5, -1.2, .35, .34, 1) + popcorn(-1.5, -1.25, .3, .28, 2) + popcorn(1.35, -.7, 2.6, .36, 3) + popcorn(-1.4, -.7, 2.9, .3, 5) + popcorn(.8, -1.3, .2, .24, 6))


@icon('pawn-shop', 24, 8)
def pawn():
    out = model('burps', 'WeedyChest_LOD0', turn=(0, -8, 0), size=1.3); z = high(out)
    out += eyes((.0, -1.0, z * .78), .42, look=(.3, -.3), brow=24, up=(-.14, 0, 1))
    for k in range(5): out += ball((-.6 + k * .3, -1.28, z * .36 - .03 * k), (.13, .1, .21), 'fffaf0', .3)
    out += tube([(-1.2, .5, z * .9), (-1.2, .5, z + 1.5), (1.1, .1, z + 1.5)], .07, '24384c', smooth=False)
    for x in (-.55, .1, .75): out += tube([(x, .1, z + 1.5), (x, .1, z + .9)], .05, '24384c', smooth=False) + ball((x, .1, z + (.72 if x != .1 else .42)), .32, 'ffc21c', .2)
    return out


if __name__ == '__main__':
    begin()
    for n, (make, az, el) in I.items():
        if len(sys.argv) < 2 or n in sys.argv[1:]: snap(n, make(), az, el, int(os.getenv('PX', '768')), int(os.getenv('SPP', '48')))
