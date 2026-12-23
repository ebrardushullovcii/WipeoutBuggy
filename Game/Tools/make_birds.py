"""Models the seagulls: one with open wings, one sitting with folded wings. Usage: python make_birds.py <ArtCache>

Same style as the island's animals: round, chunky, big eyes. X is forward, Y right, Z up, in metres, about 2 m across the wings.
Colors are painted per corner. For the material that flaps wings and turns heads, UV 0 holds how far to the side a point is on
a wing or the head (0 on the body) and 1 for the head, and UV 1 how far it is ahead of and above the neck. Needs only NumPy.
"""
import json, os, struct, sys
import numpy as np

out = os.path.join(os.path.abspath(sys.argv[-1]), 'birds')
HEX = lambda h: ((np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255 + .055) / 1.055) ** 2.4
WHITE, CREAM, GREY, SLATE, INK, BEAK, TIP = map(HEX, ('fffaf0', 'f1e6cf', 'a9b8c4', '7d909f', '16212e', 'ffb21f', 'f2671f'))
V = lambda *a: np.array(a, float)


class Bird:
    def __init__(s): s.v, s.f, s.c, s.t = [], [], [], []

    def rings(s, rings, colors, tags, close=(True, True)):
        """Skins a stack of rings. colors: one per ring."""
        base, n = len(s.v), len(rings[0])
        for r, c, t in zip(rings, colors, tags):
            s.v += list(r); s.c += [c] * n; s.t += [t] * n if not isinstance(t, list) else t
        for k in range(len(rings) - 1):
            for i in range(n):
                a, b = base + k * n + i, base + k * n + (i + 1) % n
                s.f += [(a, b, b + n), (a, b + n, a + n)]
        for end, k in ((close[0], 0), (close[1], len(rings) - 1)):
            if not end: continue
            m = len(s.v); s.v.append(np.mean(rings[k], 0)); s.c.append(colors[k]); s.t.append(tags[k] if not isinstance(tags[k], list) else tags[k][0])
            for i in range(n):
                a, b = base + k * n + i, base + k * n + (i + 1) % n
                s.f.append((m, b, a) if k == 0 else (m, a, b))

    def body(s, rows, colors, tag=(0, 0), n=12):
        """rows: x, z, half width, half height, going from back to front."""
        a = np.arange(n) * 2 * np.pi / n
        s.rings([np.stack([np.full(n, x), np.cos(a) * w, z + np.sin(a) * h], 1) for x, z, w, h in rows], colors, [tag] * len(rows))

    def ball(s, c, r, color, tag=(0, 0), n=9, l=6):
        c, r = np.array(c, float), np.array([r] * 3 if np.isscalar(r) else r, float); a = np.arange(n) * 2 * np.pi / n
        p = [np.pi * (k + .35) / (l - .3) for k in range(l)]
        s.rings([c + r * np.stack([np.cos(a) * np.sin(q), np.sin(a) * np.sin(q), np.full(n, -np.cos(q))], 1) for q in p], [color] * l, [tag] * l)

    def slab(s, pts, thick, colors, tags):
        """A wing: rows of (back edge, front edge, height) from the inside out, with rounded thickness."""
        rings = []
        for (y, x0, x1, z), h in zip(pts, thick):
            m = (x0 + x1) / 2
            rings.append(np.array([(x0, y, z), (m * .5 + x0 * .5, y, z + h * .8), (x1 * .7 + x0 * .3, y, z + h), (x1, y, z + h * .2), (x1 * .7 + x0 * .3, y, z - h * .5), (m * .5 + x0 * .5, y, z - h * .3)]))
        if pts[0][0] > pts[-1][0]: rings = [r[::-1] for r in rings]
        s.rings([r[::-1] for r in rings], colors, tags)

    def save(s, name, neck=(.36, .14)):
        v, f, c, t = np.array(s.v), np.array(s.f), np.array(s.c), np.array(s.t, np.float32)
        t[:, 0] = np.where(t[:, 1] > 0, v[:, 1], t[:, 0]); rest = (v[:, [0, 2]] - neck).astype(np.float32)
        nor = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        for k in range(3): np.add.at(nor, f[:, k], fn)
        nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
        # Unreal reads glTF (x, y, z) as (x, z, y), which also turns the faces round.
        sw = [0, 2, 1]; v, nor, f = v[:, sw].astype(np.float32), nor[:, sw].astype(np.float32), f[:, ::-1].astype(np.uint32)
        col = np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32)
        parts = [f, v, nor, col, t, rest]; blob = b''.join(p.tobytes() for p in parts); off = np.cumsum([0] + [p.nbytes for p in parts])
        acc = [dict(bufferView=0, componentType=5125, count=int(f.size), type='SCALAR')] + [dict(bufferView=i, componentType=5126, count=len(v), type=k) for i, k in ((1, 'VEC3'), (2, 'VEC3'), (3, 'VEC4'), (4, 'VEC2'), (5, 'VEC2'))]
        acc[1].update(min=v.min(0).tolist(), max=v.max(0).tolist())
        g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], materials=[dict(name='Gull')],
                 meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=1, NORMAL=2, COLOR_0=3, TEXCOORD_0=4, TEXCOORD_1=5), indices=0, material=0)])], accessors=acc,
                 bufferViews=[dict(buffer=0, byteOffset=int(off[i]), byteLength=p.nbytes, target=34963 if i == 0 else 34962) for i, p in enumerate(parts)], buffers=[dict(byteLength=len(blob))])
        j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, name + '.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
        print('BIRD', name, len(f), 'triangles, volume', round(float((np.einsum('ij,ij->i', np.array(s.v)[np.array(s.f)[:, 0]], fn)).sum() / 6), 4))


def head(b, x, z):
    H = (0, 1)
    b.ball((x, 0, z), (.185, .165, .165), WHITE, H, 12, 8)
    b.body([(x + .13, z - .035, .070, .052), (x + .24, z - .040, .052, .046), (x + .33, z - .060, .036, .036), (x + .375, z - .095, .014, .020)], [BEAK, BEAK, TIP, TIP], H, 8)
    for s in (-1, 1):
        b.ball((x + .095, s * .108, z + .050), (.055, .050, .068), WHITE, H, 8, 5)
        b.ball((x + .128, s * .124, z + .050), (.034, .032, .046), INK, H, 8, 5)
        b.ball((x + .152, s * .128, z + .072), .012, WHITE, H, 5, 4)


def torso(b, tilt):
    rows = [(-.50, .02, .05, .025), (-.38, .01, .11, .06), (-.20, -.01, .185, .135), (.0, -.02, .215, .180), (.18, .0, .20, .175), (.33, .05, .15, .14), (.42, .10, .09, .09)]
    b.body([(x, z - x * tilt * -1, w, h) for x, z, w, h in rows], [WHITE, WHITE, CREAM, CREAM, WHITE, WHITE, WHITE])


# ---- open wings
fly = Bird(); torso(fly, 0); head(fly, .47, .16)
fly.body([(-.80, .035, .20, .012), (-.62, .03, .15, .022), (-.42, .02, .08, .035)], [INK, WHITE, WHITE], n=8)
for s in (-1, 1):
    span = [(.10, -.20, .21, .06), (.30, -.24, .24, .09), (.52, -.22, .24, .11), (.72, -.20, .19, .105), (.90, -.24, .10, .09), (1.05, -.30, -.03, .075), (1.17, -.34, -.19, .065)]
    fly.slab([(s * y, x0, x1, z) for y, x0, x1, z in span], [.055, .052, .045, .036, .028, .020, .008], [GREY, GREY, GREY, GREY, SLATE, INK, INK], [(s * y, 0) for y, *_ in span])
    for k in range(2): fly.ball((-.34, s * (.06 + .02 * k), -.10), (.09, .022, .020), BEAK, n=6, l=4)
fly.save('Gull_Fly')

# ---- sitting, wings folded over the back
sit = Bird(); torso(sit, .10); head(sit, .44, .30)
sit.body([(.24, .08, .13, .13), (.34, .17, .12, .12), (.42, .25, .11, .11)], [WHITE] * 3, (0, .5), 10)
sit.body([(-.80, -.075, .10, .012), (-.62, -.06, .10, .022), (-.42, -.04, .08, .035)], [INK, WHITE, WHITE], n=8)
for s in (-1, 1):
    a = np.arange(8) * 2 * np.pi / 8; rows = []
    for x, y, z, w, h in ((-.86, .055, .0, .012, .020), (-.66, .10, .015, .024, .050), (-.40, .165, .025, .034, .095), (-.10, .205, .035, .040, .130), (.12, .190, .045, .036, .115), (.24, .150, .045, .018, .060)):
        rows.append(np.stack([np.full(8, x), s * y + np.cos(a) * w, z + np.sin(a) * h], 1))
    sit.rings(rows, [INK, INK, GREY, GREY, GREY, GREY], [(0, 0)] * 6)
    n = 6; a = np.arange(n) * 2 * np.pi / n
    sit.rings([np.stack([.02 + np.cos(a) * r, s * .085 + np.sin(a) * r, np.full(n, z)], 1) for z, r in ((-.345, .017), (-.16, .021))], [BEAK] * 2, [(0, 0)] * 2)
    sit.ball((.065, s * .085, -.348), (.085, .052, .014), BEAK, n=7, l=4)
sit.save('Gull_Sit')
