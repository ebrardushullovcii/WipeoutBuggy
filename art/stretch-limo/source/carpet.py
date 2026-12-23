"""The two models that go with the red carpet trick. Carpet: 25 x 3 m, starts at its origin and runs forward, -Y. CarpetBurrito: the same carpet rolled up with everybody inside, its origin on the axis it rolls around."""
from limo import *
LONG, HALF = 25.0, 1.5
ROUND = .52                              # how thick the burrito is, from the axis to the outside


def look():
    """The woven carpet. The picture covers 3 x 3 m and repeats."""
    m = bpy.data.materials.get('Limo_Carpet')
    if m: return m
    m = bpy.data.materials.new('Limo_Carpet'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .92; m.diffuse_color = rgb('c81a2a')
    a = nt.nodes.new('ShaderNodeTexImage'); a.image = bpy.data.images.load(os.path.join(MAPS, 'carpet.png')); a.image.name = 'Limo_Carpet_color'; nt.links.new(a.outputs[0], p.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeTexImage'); b.image = bpy.data.images.load(os.path.join(MAPS, 'carpet_normal.png')); b.image.name = 'Limo_Carpet_normal'; b.image.colorspace_settings.name = 'Non-Color'; n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = .6; nt.links.new(b.outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], p.inputs['Normal']); return m


def lay(ob, at):
    """Texture places from (across, along) in metres for every point."""
    uv = ob.data.uv_layers.new(name='UV').data
    for l in ob.data.loops: x, s = at[l.vertex_index]; uv[l.index].uv = (x / 3 + .5, s / 3)
    return ob


def strip(step=.78):
    m = Mesh(); M_ = look(); n = math.ceil((LONG - .16) / step); xs = (-HALF, -1.28, -.64, 0, .64, 1.28, HALF); m.sheet([[V((x, -(.08 + (LONG - .16) * i / n), .034 - (.012 if abs(x) == HALF else 0))) for x in xs] for i in range(n + 1)], M_, .030)
    k = 44                               # a fringe at both ends
    for y0, d in ((-.085, 1), (-LONG + .085, -1)):
        for i in range(k):
            x = -HALF + (i + .5) * 2 * HALF / k; w = HALF / k * .70; b = len(m.v); m.v += [V((x + sx * w * q, y0 + d * t * .085, z)) for t, q, z in ((0, .8, .030), (.55, 1, .030), (1, .7, .008)) for sx in (-1, 1)]
            for j in (0, 2): f = (b + j, b + j + 1, b + j + 3, b + j + 2); m.face(f if d > 0 else f[::-1], M_)
    ob = m.build('Carpet'); at = [(p.x, -p.y) for p in m.v]
    for i in range(len(at)):
        if at[i][1] < .079 or at[i][1] > LONG - .079 or (i >= len(m.v) - 12 * k): at[i] = (-1.40 + .012 * (i % 2), at[i][1])          # the fringe is gold
    return lay(ob, at)


def guests():
    """Feet, hands and a phone. Painted together with the wheels."""
    m = Mesh(); N = P['nail']
    for s, y, z, a, sk, k, spin in ((1, .02, .30, (1, -.25, .20), 'skin', 1.75, 0), (1, -.17, .20, (1, -.35, .10), 'skin', 1.75, .5), (1, .26, .06, (1, .30, .06), 'skin2', 1.85, 1.2), (1, .20, -.15, (1, .22, -.2), 'skin2', 1.85, .8), (1, -.20, -.20, (1, -.15, -.25), 'skin3', 1.65, 2.6),
                                (-1, -.10, .27, (-1, -.2, .25), 'skin3', 1.75, 0), (-1, .10, .25, (-1, .25, .22), 'skin3', 1.75, .3), (-1, -.27, -.02, (-1, -.35, 0), 'skin', 1.8, 1.5), (-1, .22, -.13, (-1, .3, -.2), 'skin2', 1.7, 2.2)):
        d = V(a).normalized(); p = V((s * HALF, y, z)); f = p + d * .16; q = d.cross(Z).normalized(); w = q * cos(spin) + d.cross(q) * sin(spin); m.tube([p - d * .22, p, f - d * .02], [.075, .068, .062], P[sk], 10); foot(m, f, d, w, 1 if spin < 1 else -1, P[sk], N if sk == 'skin' else P['foam'], k)
        if sk == 'skin2' and s > 0 and z > 0: n = d.cross(w).normalized(); m.loft([(f + d * t * k + n * (.040 if n.dot(V((0, 0, -1))) >= 0 else -.040) * k * -1, w * r * k, n * .009 * k) for t, r in ((-.07, .035), (-.04, .052), (.04, .056), (.11, .070), (.18, .062), (.205, .035))], P['sole'], 14, True)
    # two arms: one still waves, the other one still films
    for s, sh, el, wr, sk in ((1, (HALF - .1, -.30, .10), (HALF + .20, -.44, .22), (HALF + .24, -.42, .52), 'skin2'), (-1, (-HALF + .1, .30, .12), (-HALF - .22, .42, .24), (-HALF - .27, .38, .55), 'skin')):
        S_ = P[sk]; w = V(wr); m.tube(curve([sh, el, wr], 5), [.050 - .0012 * i for i in range(11)], S_, 9); m.loft([(w + Z * z, Y * a, X * b) for z, a, b in ((-.02, .036, .032), (.03, .050, .030), (.085, .062, .028), (.12, .056, .024))], S_, 12, True, .8)
        for i in range(4): y = (i - 1.5) * .031; t = (-.35, -.12, .10, .32)[i]; c = w + V((0, y, .11)); L = (.080, .098, .094, .072)[i]; dr = V((0, t, 1)).normalized() if s > 0 else V((0, 0, 1)); hook = V((0, 0, 0)) if s > 0 else V((-.045, 0, -.01)); m.tube([c, c + dr * L * .6, c + dr * L * .92 + hook], [.0185, .0175, .0135], S_, 7)
        m.tube([w + V((0, -s * .045, .035)), w + V((0, -s * .088, .075)), w + V((-.02 * (s < 0), -s * .098, .118))], [.020, .018, .014], S_, 7); m.lathe(w - Z * .035, Z, [(0, .040), (.018, .043), (.036, .040)], P['neon' if s > 0 else 'gold'], 12)
        if s < 0: m.box(w + V((-.040, 0, .170)), (.010, .056, .100), P['film'], .008); m.box(w + V((-.052, 0, .170)), (.002, .048, .086), P['lens'], .001); m.ball(w + V((-.028, .034, .245)), .011, P['steel'], 7, 4)
    return m.build('Guests')


def burrito(feet):
    M_ = look(); m = roll((0, 0, 0), ROUND, HALF, 3.6, M_, t=.032, core=.075, per=30, cols=(-1, -.93, -.8, -.55, -.28, 0, .28, .55, .8, .93, 1), lump=.032); ob = lay(m.build('CarpetBurrito'), m.flat_at); return join('CarpetBurrito', [ob, feet])


def build(feet):
    for o in (feet,):
        for l in list(o.data.uv_layers)[:1]: l.name = 'UV'
    c, b = strip(), burrito(feet); b['radius_m'] = ROUND; return dict(Carpet=c, CarpetBurrito=b)
