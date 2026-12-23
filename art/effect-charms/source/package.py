"""Builds ../effect-charms.blend: python package.py"""
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/charms.py').read())
start(); W0 = lambda f, n, k=1, p=0: sin(tau * (k * (f - 1) / (n - 1) + p))
def both(name, build, bones=None, loc=(0, 0, 0)):
    """The near version and _LOD1 on one skeleton."""
    b, J = build(0); rig = armature(name + '_Rig', {'root': (V((0, 0, 0)), V((0, 0, -.03)), None), **J}); b.make(name, rig=rig); o = build(1)[0].make(name + '_LOD1', rig=rig); o.hide_render = True; o.hide_set(True); rig.location = loc; return rig
def keep(o, bone, s): o.pose.bones[bone].scale = (s,) * 3


# ---------------- the aerial
collection('Aerial'); b, J, hooks = aerial(0); A = armature('Aerial_Rig', J); b.make('Aerial', rig=A); o = aerial(1)[0].make('Aerial_LOD1', rig=A); o.hide_render = True; o.hide_set(True); bpy.context.view_layer.update()
for i, (p, n) in enumerate(hooks):
    e = empty('Hook_%d' % (i + 1), A, size=.05, kind='ARROWS'); e.parent_type = 'BONE'; e.parent_bone = n; bpy.context.view_layer.update(); e.matrix_world = T(p, (0, 0, 180)); bpy.context.view_layer.update()
def bend(back, side=0, w=(.6, .8, 1, 1.2, 1.4)): [turn(A, 'a%d' % (i + 1), -back * w[i] / 5, side * w[i] / 5) for i in range(5)]
def whip(f, n, a, back, side): [turn(A, 'a%d' % (i + 1), -(back + a * W0(f, n, 2, -.07 * i)) * (.6 + .2 * i) / 5, (side * W0(f, n, 1, .2 - .06 * i)) * (.6 + .2 * i) / 5) for i in range(5)]
clip(A, 'Aerial_Idle', 61, lambda f: whip(f, 61, 1.2, 0, 2.2)); clip(A, 'Aerial_Drive', 41, lambda f: whip(f, 41, 2.6, 10, 2.5))
clip(A, 'Aerial_Land', 37, lambda f: [turn(A, 'a%d' % (i + 1), -(ease([(1, 0), (5, 10), (10, -6), (15, 7), (20, -4), (26, 2.5), (32, -1), (37, 0)], f - .5 * i if 1 < f < 37 else f)) * (.5 + .25 * i) / 5 * 1.1, 0) for i in range(5)], 1); rest(A)
b = B(); b.tube([(0, 0, 0), (0, 0, 1)], [.030, .021], 'navy', 8); b.make('Aerial_Rod')

# ---------------- the charms, side by side in the file, each on its own origin
collection('Charms'); C1 = both('Charm_WetSocks', wet_socks, loc=(.6, 0, 1.2))
def drip(f, k, p, n=61):
    t = ((f - 1) / (n - 1) + p) % 1; q = C1.pose.bones[k]; s = ease([(0, .02), (.5, 1), (.55, 1), (.80, 1), (.84, .02), (1, .02)], t); shift(C1, k, (0, 0, -.42 * max(0, (t - .55) / .27) ** 2 if t < .84 else 0)); keep(C1, k, s)
def flap(f):
    for k, a, p in (('sock.L', 10, 0), ('sock.R', 9, .3)): turn(C1, k, a * W0(f, 61, 1, p) + 3 * W0(f, 61, 3, p) - (8 if k == 'sock.R' else 1), 5 * W0(f, 61, 2, p + .1))
    turn(C1, 'tag', 9 * W0(f, 61, 2, .2), 10 * W0(f, 61, 1, .6)); drip(f, 'drip.L', 0); drip(f, 'drip.R', .5)
clip(C1, 'WetSocks_Drip', 61, flap, 1); rest(C1)
C2 = both('Charm_Grudge', grudge, loc=(1.1, 0, 1.2))
def over(f, *k): C2.pose.bones['cover'].scale = (1, ease([(k[0] - 3, 1), (k[0], .4), (k[1], .4), (k[1] + 3, 1), (k[2] - 3, 1), (k[2], .4), (k[3], .4), (k[3] + 3, 1)], f), 1); shift(C2, 'cover', V((0, .056, .006)) * ease([(k[0], 0), (k[1], 1), (k[2], 1), (k[3], 0)], f))          # its holes slide round the rings, so it ends up behind the pad; it curls up on the way, to stay clear of the charm above
def pad(f): over(f, 25, 31, 79, 84); turn(C2, 'cover', ease([(1, 0), (14, 6), (22, 0), (34, -338), (40, -326), (46, -334), (76, -332), (86, 8), (90, -4), (97, 0)], f)); turn(C2, 'pencil', 8 * W0(f, 97, 3), 12 * W0(f, 97, 2, .1))
clip(C2, 'Grudge_Flap', 97, pad, 1)
clip(C2, 'Grudge_Write', 25, lambda f: (over(f, 4, 6, 19, 22), turn(C2, 'cover', ease([(1, 0), (3, -20), (7, -338), (18, -338), (23, -10), (25, 0)], f)), shift(C2, 'pencil', V((-.10, -.035, .02)) * ease([(1, 0), (6, 1), (19, 1), (25, 0)], f) + V((.03 * sin(f * 2.1), 0, .025 * cos(f * 3.3))) * (7 <= f <= 18)), turn(C2, 'pencil', ease([(1, 0), (6, 25), (19, 25), (25, 0)], f), ease([(1, 0), (6, 30), (19, 30), (25, 0)], f))), 1); rest(C2)
C3 = both('Charm_ShowOff', show_off, loc=(1.6, 0, 1.2)); clip(C3, 'ShowOff_Swing', 61, lambda f: turn(C3, 'card', 7 * W0(f, 61, 2), 9 * W0(f, 61, 1, .1), 14 * W0(f, 61, 1, .35)))
clip(C3, 'ShowOff_Score', 37, lambda f: (turn(C3, 'card', 0, ease([(1, 0), (5, -8), (12, 10), (20, -6), (28, 3), (37, 0)], f), ease([(1, 0), (4, -25), (24, 740), (29, 712), (37, 720)], f)), keep(C3, 'card', ease([(1, 1), (5, .85), (12, 1.18), (28, 1.1), (37, 1)], f))), 1); rest(C3)
C4 = both('Charm_Snacks', snacks, loc=(2.1, 0, 1.2)); clip(C4, 'Snacks_Swing', 61, lambda f: turn(C4, 'dog', 8 * W0(f, 61, 2), 7 * W0(f, 61, 1, .1), 16 * W0(f, 61, 1, .4)))
clip(C4, 'Snacks_Eat', 25, lambda f: (turn(C4, 'dog', 0, ease([(1, 0), (6, 14), (11, -14), (16, 9), (21, -4), (25, 0)], f)), keep(C4, 'dog', ease([(1, 1), (6, 1.2), (11, .86), (17, 1.08), (25, 1)], f))), 1); rest(C4)
C5 = both('Charm_CactusHug', cactus, loc=(2.6, 0, 1.2))
def arms(u, f_, up=0): [(turn(C5, 'upper.' + k, 0, -s * up, -s * u), turn(C5, 'fore.' + k, 0, -s * f_, 0)) for k, s in (('L', 1), ('R', -1))]
clip(C5, 'CactusHug_Wave', 61, lambda f: (arms(8 * W0(f, 61, 1), 10 * W0(f, 61, 2) - 6, 7 * W0(f, 61, 2, .1)), turn(C5, 'body', 0, 4 * W0(f, 61, 1, .2))))
clip(C5, 'CactusHug_Hug', 41, lambda f: (arms(ease([(1, 0), (7, -28), (13, 66), (17, 58), (21, 68), (25, 60), (31, 64), (41, 0)], f), ease([(1, 0), (7, -16), (13, 84), (31, 84), (41, 0)], f), ease([(1, 0), (7, 16), (13, -4), (31, -4), (41, 0)], f)), turn(C5, 'body', ease([(1, 0), (7, -12), (13, 12), (31, 10), (41, 0)], f), ease([(1, 0), (13, 0), (18, 9), (24, -9), (30, 6), (41, 0)], f)), keep(C5, 'body', ease([(1, 1), (7, 1.05), (13, .95), (31, .97), (41, 1)], f))), 1); rest(C5)

# ---------------- over the car, on the road and on the enemies
collection('Ground and enemies'); D = both('Pickup_HotDog', hot_dog, loc=(4, 0, 0)); clip(D, 'HotDog_Bob', 61, lambda f: (shift(D, 'dog', (0, 0, .06 + .06 * W0(f, 61, 1, -.25))), turn(D, 'dog', 0, 4 * W0(f, 61, 2), 22 * W0(f, 61, 1)))); rest(D)
for art, n, x in (('card', 'Score_6_5', 0), ('card7', 'Score_7', 1.2)):
    def big(d, art=art):
        b, J = show_off(d, art, 4); k = 4; b.v = [V((p.x, p.y, p.z + .240 + .028)) * k for p in b.v]; return b, {'card': (V((0, 0, 0)), V((0, 0, .5)), 'root')}
    S = both(n, big, loc=(5.2 + x, 0, 0)); clip(S, 'Score_Pop', 46, lambda f: (keep(S, 'card', ease([(1, .02), (7, 1.18), (11, .94), (15, 1), (38, 1), (41, 1.08), (46, .02)], f)), turn(S, 'card', 0, ease([(1, -30), (8, 10), (14, -6), (20, 3), (26, 0), (46, 0)], f), ease([(1, -200), (9, 12), (15, 0), (46, 0)], f))), 1); rest(S)
SX = 7.6
with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (a, c): c.objects = ['surfer-crowd']
r = c.objects[0]; BONES = [(q.name, q.head_local.copy(), q.tail_local.copy(), q.parent and q.parent.name, q.matrix_local.copy()) for q in r.data.bones]; COL.objects.link(r); r.name = 'Sock_Rig'; r.location = (SX, 0, 0); r.animation_data_clear(); rest(r)
for s, n in ((1, 'Sock_L'), (-1, 'Sock_R')):
    for d in (0, 1): o = wet_foot(s, d).make(n + ('_LOD1' if d else ''), rig=r); d and (setattr(o, 'hide_render', True), o.hide_set(True))
for act in [a for a in bpy.data.actions if not any(a == t.strips[0].action for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks)]: bpy.data.actions.remove(act)
for f, n, x in ((kick_me, 'Note_KickMe', 9), (lambda d: spines(), 'Spines', 9.8), (lambda d: footprint(), 'Footprint', 10.4), (lambda d: drops(), 'Drops', 11)): o = f(0).make(n); o.location.x = x; n == 'Note_KickMe' and (lambda q: (setattr(q, 'hide_render', True), q.hide_set(True), setattr(q.location, 'x', x)))(f(1).make(n + '_LOD1'))
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.nla_tracks:
        for i, t in enumerate(o.animation_data.nla_tracks): t.mute = i > 0
for m in list(bpy.data.materials):
    if not m.users: bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if not i.users: bpy.data.images.remove(i)
bpy.context.scene.frame_set(1); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.dirname(HERE) + '/effect-charms.blend', compress=True)
for o in bpy.data.objects:
    if o.type == 'MESH': print('RESULT', o.name, tris(o), [round(q, 2) for q in o.dimensions])
print('RESULT materials', len(bpy.data.materials), 'images', [tuple(i.size) for i in bpy.data.images], 'clips', sorted({t.name for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks}))
