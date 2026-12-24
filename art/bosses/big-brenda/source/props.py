"""Loose pieces that the game places by itself: python props.py     -> brenda-props.blend, each piece one object without bones"""
from base import *
import brenda as B


def main():
    t0 = time.time(); reset(); M = {}; obs = []; at = dict(Brenda_Egg=(0, 0, 0), Brenda_Egg_Cracked=(4, 0, 0), Brenda_Shell=(8, 0, 0), Brenda_Omelette=(13, 0, 0), Brenda_Feather=(17, 0, 0))
    M['inside'] = Paint('BP inside', 'ffe9c0', .5, wear=0, grain=.2, ao=.5).finish(); M['white'] = Paint('BP white', 'fffaf0', .3, wear=0, grain=.2, ao=.4).finish(); M['yolk'] = Paint('BP yolk', 'ffb01c', .12, wear=0, grain=.25, ao=.3).finish(); M['crisp'] = Paint('BP crisp', 'd9984a', .5, wear=0, grain=.8, ao=.4).finish()
    M['shell'] = Paint('BP shell', 'fff8ea', .4, wear=0, grain=.1, ao=.3).finish(); M['teal'] = Paint('BP teal', '12a5a8', .35, wear=0, grain=.3).finish(); M['orange'] = Paint('BP orange', 'ff8a1f', .35, wear=0, grain=.3).finish(); M['green'] = Paint('BP green', '4fa84a', .5, wear=0, grain=.5).finish()
    N = 22
    for name, pics in (('Brenda_Egg', ('eggflowers',)), ('Brenda_Egg_Cracked', ('eggflowers', 'eggcracks'))):
        b = V(at[name]); mt = B.egg_paint('BP ' + name, b, *pics).finish(); m = Mesh(); zs = [.9 - .9 * cos(pi * i / 13) for i in range(14)]; m.lathe(b, Z, [(z, B.egg_r(z)) for z in zs], mt, N, cap=False); o = m.build(name)
        if 'Crack' in name:      # a few pieces already stand away from the rest
            for v in o.data.vertices:
                a = math.atan2(v.co.x - b.x, -(v.co.y - b.y)); z = v.co.z - b.z; k = .035 * (sin(a * 5) > .35) * math.exp(-((z - .92) / .22) ** 2); v.co.x += (v.co.x - b.x) * k; v.co.y += (v.co.y - b.y) * k
        kit.pivot(o, b + Z * .9); obs.append(o)
    b = V(at['Brenda_Shell']); mt = {'eggwhite': B.egg_paint('BP half', b, 'eggflowers').finish(), 'egginside': M['inside']}
    old = B.put; B.put = lambda o, w: o; lo, top = B.egg(mt, b, ('Brenda_Shell', 'x')); B.put = old; D.objects.remove(top); kit.pivot(lo, b); obs.append(lo)
    # omelette: flat, wobbly edge, two yolks, bits of shell with flowers on them, some chives
    b = V(at['Brenda_Omelette']); rnd = random.Random(4); m = Mesh(); n = 36; R = [1.38 + .1 * sin(3 * a + 1) + .07 * sin(5 * a) + .045 * sin(9 * a + 2) for a in np.linspace(0, tau, n + 1)[:-1]]; rows = []
    for k, z in ((1., .0), (1.0, .05), (.93, .085), (.74, .07), (.45, .1), (.18, .12)):
        rows.append(len(m.v)); m.v += [b + V((cos(tau * j / n) * R[j] * k, sin(tau * j / n) * R[j] * k, z + .012 * sin(j * 1.7 + k * 9) * (k < .95))) for j in range(n)]
    for i in range(5):
        for j in range(n): m.face((rows[i] + j, rows[i] + (j + 1) % n, rows[i + 1] + (j + 1) % n, rows[i + 1] + j), M['crisp' if i < 2 else 'white'])
    m.face([rows[-1] + j for j in range(n)], M['white'])
    for x, y, r in ((-.42, .1, .42), (.45, -.18, .38)): m.lathe(b + V((x, y, .06)), Z, [(.0, r * 1.05), (.1, r * .95), (.19, r * .62), (.22, 0)], M['yolk'], 14, cap=False)
    for i in range(7): a = rnd.uniform(0, tau); r = rnd.uniform(.75, 1.2); p = b + V((cos(a) * r, sin(a) * r, .12)); s_ = rnd.uniform(.1, .17); u = V((cos(a * 3), sin(a * 3), .35)).normalized(); v = Z.cross(u).normalized(); c = M[('shell', 'teal', 'orange')[i % 3]]; m.loft([(p, u * s_, v * s_ * .8), (p + Z * .035, u * s_ * .9, v * s_ * .7)], c, 5)
    for i in range(12): a = rnd.uniform(0, tau); r = rnd.uniform(.2, 1.15); p = b + V((cos(a) * r, sin(a) * r, .135)); d = V((cos(a * 5), sin(a * 5), .1)); m.tube([p - d * .055, p + d * .055], .02, M['green'], 4)
    o = m.build('Brenda_Omelette'); kit.pivot(o, b); obs.append(o)
    # one feather, lying on its back like a little boat, 1.2 m long
    b = V(at['Brenda_Feather']); M['feather'] = Paint('BP feather', 'fff8ec', .6, wear=0, grain=.3, ao=.5).finish(); M['down'] = Paint('BP down', 'f0d6b0', .7, wear=0, grain=.5, ao=.5).finish(); M['quill'] = Paint('BP quill', 'e0a94e', .4, wear=0, grain=.3).finish(); m = Mesh()
    curl = lambda t: b + V((.16 * sin(t * 2.4), -.5 + 1.15 * t, .06 + .30 * (2 * t - .8) ** 2)); wide = lambda t: .30 * sin(pi * min(1, t * .93 + .06)) ** .62 * (1 - .25 * t); L = 13
    for s_ in (1, -1):      # the two halves of the blade: barbs that stand apart at the edge, with a tear or two
        rows = []
        for i in range(L):
            t = i / (L - 1); c = curl(.12 + .88 * t); w = wide(t) * (1 if i % 2 else .8) * (.55 if (s_, i) in ((1, 5), (-1, 8)) else 1); n = len(m.v); rows.append(n); m.v += [c + V((s_ * w * k, w * .55 * k, .07 * sin(k * 2.6) + dz)) for dz in (.02, -.015) for k in (0, .5, 1)]
        for i in range(L - 1):
            p, q = rows[i], rows[i + 1]; mt = M['down' if i < 3 else 'feather']
            for k in (0, 1): f = (p + k, p + k + 1, q + k + 1, q + k); g = tuple(v + 3 for v in f); m.face(f[::s_], mt); m.face(g[::-s_], mt)
            e = (p + 2, p + 5, q + 5, q + 2); m.face(e[::s_], mt)
    m.tube([curl(t) + V((0, 0, .02)) for t in np.linspace(-.12, .97, 9)], [.035, .035, .03, .028, .024, .02, .016, .012, .006], M['quill'], 6); o = m.build('Brenda_Feather'); kit.pivot(o, b); obs.append(o)
    for o in obs: o['texel'] = 1.
    kit.bake_atlas('brenda-props', obs, 2048, 8, normal=True); im = [i for i in D.images if i.name.startswith('brenda-props')]
    for i in im:
        if i.size[0] > 1024: i.scale(1024, 1024); i.pack()
    for o in obs:
        o.pop('texel', None); [o.data.color_attributes.remove(a) for a in list(o.data.color_attributes)]; c = np.array([v.co for v in o.data.vertices]); print('%-20s %5d triangles, from %s to %s' % (o.name, tri_count(o), c.min(0).round(2), c.max(0).round(2)))
    D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'brenda-props.blend'), compress=True); print('T', round(time.time() - t0))


main()
