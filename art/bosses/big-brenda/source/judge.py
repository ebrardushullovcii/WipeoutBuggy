"""The farmer's judge. He comes past with a clipboard and takes the rosette. python judge.py bake | rig"""
from base import *
import brenda as B
from anim import Track, ease
tr = lambda f, *k: Track(q=list(k))('q', f)
POLE = 4.3; NAME = 'brenda-judge'
S1 = V((-.42, .02, 1.28)); GRIP = V((-.34, -.42, 1.12)); BONE = {}


def bones():
    def b(n, p, q, par=None): BONE[n] = (tuple(V(p)), tuple(V(q)), par)
    BONE.clear(); b('root', (0, 0, 0), (0, 0, .5)); b('hips', (0, 0, .78), (0, 0, 1.0), 'root'); b('chest', (0, 0, 1.0), (0, 0, 1.4), 'hips'); b('head', (0, -.02, 1.42), (0, -.02, 2.0), 'chest')
    for s, t in ((1, '_L'), (-1, '_R')):
        E = V((s * .62, .08, 1.02)); H = V((s * .5, -.24, .92)); S = V((s * .42, .02, 1.28)); b('arm' + t, S, E, 'chest'); b('fore' + t, E, H, 'arm' + t); b('leg' + t, (s * .19, 0, .76), (s * .2, -.03, .44), 'hips'); b('shin' + t, (s * .2, -.03, .44), (s * .2, 0, .12), 'leg' + t)
    b('pole', (0, 0, 5), (0, 0, 5 + POLE), 'root'); b('jaws', (0, 0, 5 + POLE), (0, 0, 5.3 + POLE), 'pole'); b('prize', (0, 0, 5 + POLE), (0, -.5, 5 + POLE), 'root')


# ------------------------------------------------------------------ where he is, shared with her clip
def place(f):
    x = tr(f, (1, -8.6), (21, 1.35, 'l'), (47, 1.35), (52, 1.75, 'in'), (190, 17.6, 'l')); yaw = tr(f, (1, 90), (18, 90), (25, 176), (41, 176), (48, 90)); return Matrix.Translation((x, -7.6, 0)) @ Matrix.Rotation(radians(yaw), 4, 'Z')
def grip(f): return place(f) @ GRIP
def tip(f):
    k = tr(f, (20, 0), (30, 1.0), (33, 1), (45, 0)); c = place(f) @ V((-.55, 2.3, 4.35 + .1 * sin(f * tau / 8) * (f < 20 or f > 48))); r = B.ROS + B.ros_n() * .45 + V((0, 0, .1)) * sin(f) * (24 < f < 31); g = grip(f); d = (c.lerp(r, k) - g); return g + d if k > .6 else g + d.normalized() * max(d.length, POLE * .92)


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('BJ ' + k, *a, **q); return p[k]
    add('skin', 'f0a878', .5, wear=0, grain=.3, ao=.5); add('nose', 'e98a68', .45, wear=0, grain=.3, ao=.4); add('hair', 'f2ead8', .7, wear=.2, grain=.5, ao=.6); add('mouth', '7a2430', .5, wear=0, ao=.2)
    e = add('eye', 'fffdf5', .1, wear=0, grain=.02, ao=.1); [e.decal('iris', projector('j%d' % s, (s * .125, -.45, 1.77), X, Z, .13, .13, .4), .05) for s in (-1, 1)]
    add('jacket', '2f7d6b', .8, wear=.3, wear_col='69b59f', grain=.9, ao=.7, bump=.3, bump_scale=30); add('patch', 'b5682c', .7, wear=.3, grain=.5); add('shirt', 'fff4e0', .6, wear=0, grain=.3); add('tie', 'e0302a', .45, wear=.2); add('trousers', 'b98a4c', .85, wear=.3, grain=.7, ao=.7); add('boots', '5a3320', .4, wear=.6, wear_col='b97a4a', grain=.6)
    add('straw', 'f0c766', .75, wear=.4, wear_col='fff0b0', grain=.9, ao=.6, bump=.4, bump_scale=26); add('band', '2459c9', .5, wear=.2); add('gold', 'ffb52a', .26, .35, wear=.4); add('wood', 'a8662e', .6, wear=.5, wear_col='e0a262', grain=.8); add('red', 'e0302a', .4, wear=.35); add('navy', '14305a', .4, wear=.4)
    c = add('board', '9a5b2a', .6, wear=.4, grain=.6); c.decal('clipboard', projector('cb', (.5, -.52, 1.14), V((1, .0, 0)), V((0, .35, 1)), .46, .57, .5), .2); M_ = B.ros_n(); add('medal', 'fff4e0', .35, wear=0, grain=.1, ao=.2).decal('rosette', projector('jr', (0, -.3, 5 + POLE), X, Z, 1.16, 1.16, .9), .3)
    return {k: v.finish() for k, v in p.items()}


def make():
    bones(); M = paints(); out = []
    j = solid('BJ_Torso', [('+', ell((0, .02, 1.02), (.42, .34, .36)), 0), ('+', ell((0, -.05, .9), (.4, .36, .26)), .15), ('+', cone((-.3, .02, 1.28), (.3, .02, 1.28), .15, .15), .15), ('-', cone((0, -.5, 1.42), (0, -.42, .98), .13, .02), .03)], 620, M['jacket'], .035); c = coords(j); w = st(c[:, 2], .86, 1.08); out.append(put(j, {'chest': w, 'hips': 1 - w}))
    m = Mesh(); m.ball((0, -.2, 1.22), (.2, .17, .24), M['shirt'], 10, 6); lock(m, [(0, -.38, 1.36), (0, -.42, 1.2), (0, -.44, .98)], [.045, .075, .02], M['tie'], 6, 2, X, .4); [m.lathe((0, -.4 + .02 * i, .92 - .13 * i), (0, -1, 0), [(0, .035), (.03, .03), (.03, 0)], M['gold'], 8) for i in range(2)]
    m.tube([(cos(a) * .19, sin(a) * .17 - .02, 1.4) for a in np.linspace(0, tau, 13)[:-1]], .06, M['shirt'], 6, closed=True); out.append(put(m.build('BJ_Shirt'), 'chest'))
    C = V((0, -.06, 1.72)); h = solid('BJ_Head', [('+', ell(C, (.33, .33, .33)), 0), ('+', ell(C + V((0, -.08, -.18)), (.27, .25, .17)), .12), ('+', cone((0, 0, 1.35), (0, -.02, 1.55), .13, .14), .06)] + [('+', ell(C + V((s * .34, .03, -.02)), (.05, .08, .1)), .03) for s in (-1, 1)], 620, M['skin'], .03); out.append(put(h, 'head')); m = Mesh()
    m.ball(C + V((0, -.38, -.04)), (.09, .12, .085), M['nose'], 10, 6); m.tube([C + V((x, -.3 - .035 * cos(x * 9), -.2 + .5 * x * x + .12 * x)) for x in np.linspace(-.12, .12, 6)], [.008, .015, .017, .017, .015, .008], M['mouth'], 5)
    for s in (-1, 1):
        m.ball(C + V((s * .125, -.29, .06)), (.095, .08, .1), M['eye'], 10, 6, (pi / 2, 0, 0)); m.tube([C + V((s * .13 + cos(a) * .125, -.385 + .05 * abs(cos(a)), .05 + sin(a) * .125)) for a in np.linspace(0, tau, 15)[:-1]], .018, M['gold'], 5, closed=True); lock(m, [C + V((s * .03, -.36, .2)), C + V((s * .14, -.37, .235)), C + V((s * .27, -.29, .19))], [.025, .04, .01], M['hair'], 6, 2)
        lock(m, [C + V((s * .31, -.06, .1)), C + V((s * .35, -.09, -.06)), C + V((s * .3, -.14, -.22))], [.05, .085, .03], M['hair'], 7, 2, Y, .6)
    m.tube([C + V((-.02, -.39, .06)), C + V((.02, -.39, .06))], .015, M['gold'], 5); T = C + V((0, .02, .2)); m.lathe(T, V((0, -.06, 1)), [(-.01, .3), (-.02, .5), (.02, .64), (.05, .63), (.03, .48), (.06, .33), (.22, .3), (.3, .22), (.32, 0)], M['straw'], 18, cap=False); m.lathe(T, V((0, -.06, 1)), [(.05, .335), (.06, .35), (.13, .335), (.14, .32)], M['band'], 18, cap=False)
    lock(m, [T + V((.3, 0, .1)), T + V((.38, .05, .3)), T + V((.36, .18, .5))], [.03, .07, .01], M['hair'], 6, 2, Y, .3); out.append(put(m.build('BJ_Face'), 'head'))
    for s, t in ((1, '_L'), (-1, '_R')):
        S, E, H = [V(BONE['arm' + t][0]), V(BONE['arm' + t][1]), V(BONE['fore' + t][1])]; m = Mesh(); m.tube([S, S.lerp(E, .6), E], [.15, .125, .115], M['jacket'], 9); m.ball(S, .15, M['jacket'], 9, 6); m.ball(E, .115, M['jacket'], 8, 5); out.append(put(m.build('BJ_Arm' + t), 'arm' + t)); m = Mesh(); m.tube([E, E.lerp(H, .8)], [.11, .12], M['jacket'], 9); m.ball(E + V((s * .06, .07, 0)), (.07, .07, .08), M['patch'], 8, 5); m.tube([E.lerp(H, .75), E.lerp(H, .92)], .125, M['shirt'], 9); m.ball(H, (.12, .13, .11), M['skin'], 9, 6)
        [m.ball(H + V((s * -.03 * 0 + (k - 1.5) * .05, -.1, -.03)), (.032, .07, .045), M['skin'], 6, 4) for k in range(4)]
        if s > 0: R = Matrix.Rotation(.337, 3, 'X') @ Matrix.Rotation(0, 3, 'Z'); m.box((.5, -.46, 1.12), (.25, .02, .31), M['board'], .015, (-.337, 0, 0)); m.box((.5, -.38, 1.42), (.09, .035, .04), M['gold'], .015, (-.337, 0, 0))
        out.append(put(m.build('BJ_Fore' + t), 'fore' + t))
        a, k, z = V((s * .19, 0, .76)), V((s * .2, -.03, .44)), V((s * .2, 0, .12)); m = Mesh(); m.tube([a, k], [.19, .15], M['trousers'], 9); m.ball(k, .15, M['trousers'], 8, 5); out.append(put(m.build('BJ_Leg' + t), 'leg' + t)); m = Mesh(); m.tube([k, k.lerp(z, .5)], [.15, .15], M['trousers'], 9); m.tube([k.lerp(z, .42), z], [.15, .13], M['boots'], 9); m.ball((s * .21, -.12, .1), (.13, .25, .1), M['boots'], 10, 6, None, .8); m.tube([k.lerp(z, .42) + V((cos(e) * .15, sin(e) * .15, 0)) for e in np.linspace(0, tau, 11)[:-1]], .03, M['boots'], 5, closed=True); out.append(put(m.build('BJ_Shin' + t), 'shin' + t))
    m = Mesh(); o = V((0, 0, 5)); m.tube([o - Z * .5, o + Z * (POLE - .3)], .045, M['wood'], 7); m.tube([o + Z * .0, o + Z * .5], .06, M['red'], 7); m.tube([o - Z * .5, o - Z * .4], .07, M['navy'], 7); m.box(o + Z * (POLE - .3), (.08, .06, .12), M['gold'], .02); out.append(put(m.build('BJ_Pole'), 'pole'))
    m = Mesh(); [lock(m, [o + Z * (POLE - .3) + X * s * .05, o + Z * (POLE - .1) + X * s * .2, o + Z * (POLE + .1) + X * s * .06], [.045, .05, .03], M['red'], 6, 3, Y, .8) for s in (-1, 1)]; out.append(put(m.build('BJ_Jaws'), 'jaws'))
    # the same rosette, for the moment she loses hers
    m = Mesh(); n = -Y; a, b = X, Z; c = V((0, 0, 5 + POLE))
    for R, r0, d, mt, N in ((.95, .3, .0, 'gold', 20), (.74, .25, .14, 'red', 18)):
        base = len(m.v)
        for j in range(2 * N): e = tau * j / (2 * N); q = a * cos(e) + b * sin(e); h_ = .075 * (1 if j % 2 else -1); m.v += [c + n * (d + .06) + q * r0, c + n * (d + h_) + q * R * (1 if j % 2 else .955), c + n * (d - .12 + h_ * .3) + q * R * .9]
        for j in range(2 * N): i, k = base + 3 * j, base + 3 * ((j + 1) % (2 * N)); m.face((i, k, k + 1, i + 1)[::-1], M[mt], True); m.face((i + 1, k + 1, k + 2, i + 2)[::-1], M[mt], True)
        if (m.v[base + 1] - m.v[base]).cross(m.v[base + 4] - m.v[base]).dot(n) < 0: m.f[-4 * N:] = [f[::-1] for f in m.f[-4 * N:]]
        if d == 0: i = [base + 3 * j + 2 for j in range(2 * N)]; m.face(i if (m.v[i[1]] - m.v[i[0]]).cross(m.v[i[N]] - m.v[i[0]]).dot(n) < 0 else i[::-1], M['gold'], True)
    m.lathe(c, n, [(-.05, .5), (.2, .59), (.27, .59), (.3, .55)], M['gold'], 24, cap=False); m.lathe(c, n, [(.26, .59), (.29, .56), (.29, .0)], M['medal'], 24, cap=False)
    for x, L, mt in ((-.3, 1.35, 'red'), (.3, 1.55, 'gold')): m.loft([(c + a * (x * (.5 + t * .9)) - Z * (.45 + L * t) + Y * .05, a * (.2 + .06 * t), n * .025) for t in np.linspace(0, 1, 5)], M[mt], 6, k=.4)
    out.append(put(m.build('BJ_Prize'), 'prize')); return M, out


def pose(f):
    from pose import limb, turn, TINY
    P = place(f); W = {'root': Matrix()}; mv = 1 if f < 21 or f > 48 else 0; mv = min(1, max(0, tr(f, (18, 1), (22, 0), (47, 0), (51, 1)))); ph = tau * f / 17; Rz = P.to_3x3()
    look_ = tr(f, (18, 0), (25, -34), (33, -34), (37, 22), (43, 22), (47, 0)); tick = 1 if 35 < f < 43 else 0
    loc = Matrix.Translation(P.translation) @ Rz.to_4x4(); hip = V(BONE['hips'][0]); H = about(hip, Matrix.Rotation(.10 * sin(ph) * mv, 3, 'Z') @ Matrix.Rotation(.05 * mv, 3, 'X'), (0, 0, .05 * abs(cos(ph)) * mv - .03)); W['hips'] = loc @ H
    def on(par, n, R=None, off=(0, 0, 0), sc=1): W[n] = W[par] @ about(V(BONE[n][0]), R, off, sc)
    r = lambda a, ax: Matrix.Rotation(radians(a), 3, ax)
    on('hips', 'chest', r(-6 * sin(ph) * mv, 'Z') @ r(-tr(f, (22, 0), (29, 10), (34, 8), (42, 0)), 'X')); on('chest', 'head', r(tr(f, (48, 0), (54, -30), (62, -30), (68, 0)), 'Z') @ r(look_ + 3 * sin(2 * ph) * mv, 'X') @ r(5 * sin(ph) * mv, 'Y'))
    for s, t, q in ((1, '_L', 0), (-1, '_R', pi)):
        a = ph + q; ft = V((s * .2, -.36 * cos(a) * mv, .12 + max(0, sin(a)) * .22 * mv)); a0, k0, z0 = V((s * .19, 0, .76)), V((s * .2, -.03, .44)), V((s * .2, 0, .12)); h1 = H @ a0; k1 = limb(h1, ft, (k0 - a0).length, (z0 - k0).length, -Y)
        W['leg' + t] = loc @ (Matrix.Translation(h1) @ turn(a0, k0, h1, k1, X, X).to_4x4() @ Matrix.Translation(-a0)); W['shin' + t] = loc @ (Matrix.Translation(k1) @ turn(k0, z0, k1, ft, X, X).to_4x4() @ Matrix.Translation(-k0))
    g, tp = grip(f), tip(f); d = (tp - g).normalized(); W['pole'] = Matrix.Translation(tp) @ Z.rotation_difference(d).to_matrix().to_4x4() @ Matrix.Translation(-V((0, 0, 5 + POLE))); on('pole', 'jaws', None)
    e, l = V(BONE['arm_R'][1]), V(BONE['fore_R'][1]); s0 = V(BONE['arm_R'][0]); S = W['chest'] @ s0; E = limb(S, g, (e - s0).length, (l - e).length, Rz @ V((-.6, .5, -.6))); W['arm_R'] = Matrix.Translation(S) @ turn(s0, e, S, E, Y, Rz @ Y).to_4x4() @ Matrix.Translation(-s0); W['fore_R'] = Matrix.Translation(E) @ turn(e, l, E, g, Z, Z).to_4x4() @ Matrix.Translation(-e)
    on('chest', 'arm_L', r(9 * sin(ph) * mv + tick * 4 * sin(f * 1.6), 'X')); on('arm_L', 'fore_L', r(-14 * tick + tr(f, (30, 0), (35, -14), (43, -14), (47, 0)) * .5, 'X'))
    W['prize'] = about(V(BONE['prize'][0]), r(13 * math.exp(-max(0, f - 33) / 40) * sin((f - 33) * .4), 'Y') @ r(6 * sin(ph) * mv, 'X'), tp - V(BONE['prize'][0]), TINY if f < 60 else 1); return W


if __name__ == '__main__':
    t0 = time.time()
    if ARGS[0] == 'bake':
        reset(); M, obs = make(); [o.__setitem__('texel', 1.7) for o in obs if 'Face' in o.name or 'Head' in o.name]; kit.bake_atlas(NAME, obs, 2048, 4); bpy.context.view_layer.update(); o = join('Brenda_Judge', obs); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/judge-baked.blend')
    else:
        import pose as PZ
        bpy.ops.wm.open_mainfile(filepath=WORK + '/judge-baked.blend'); bones(); o = D.objects['Brenda_Judge']; lo = lighter(o, 'Brenda_Judge_LOD1', 1500); arm = rig('BJ_Rig', BONE, [o, lo]); world_clip(arm, BONE, 'Judge', 189, False, lambda i: pose(i + 1), ('prize',)); bpy.context.scene.render.fps = 30; import anim; anim.use(arm, 'Judge', 1); lo.hide_render = True; lo.hide_set(True); bpy.context.scene.frame_end = 190
        D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, NAME + '.blend'), compress=True); print('JUDGE', tri_count(o), tri_count(lo), max(len(v.groups) for v in o.data.vertices))
    print('T', round(time.time() - t0, 1))
