"""Finished pictures. python shots.py name [width] [samples] -> renders/name.jpg from 1200 px on, else work/name.png
On the beach: hero, beside, savings, shark, moves, pile, pile-far, distance. On a plain background: every name in CLOSE.
Borrows the beach, palms and light of the lightning tower, so all towers stand in the same place."""
import json
import random
import sys
import stage as st
import moves
from kit import *
NAME = sys.argv[1]; WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 700; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 12; ART = st.ART; BIG = WIDTH >= 1200
CLOSE = {                                       # tiers or loose pieces, clip, seconds, turn, height of the camera in degrees, middle, height of the view, width : height
    'face': ((0, 0), 'Idle', .3, -8, 3, (0, 0, 8.7), 8.4, 1.4), 'laugh': ((0, 0), 'Laugh', .25, 14, 3, (0, 0, 8.7), 8.8, 1.4), 'glove': ((0, 0), 'Idle', .3, -22, 4, (3.0, 0, 9.4), 3.8, 1.2), 'bank': ((0, 0), 'Idle', .3, 14, 6, (0, 0, 2.7), 6.6, 1.5), 'back': ((0, 0), 'Idle', .3, 205, 8, (0, 0, 7.2), 15.5, 1.),
    'peek': ((0, 0), 'Snap', .6, -10, 2, (0, 0, 7.2), 7.6, 1.6), 'closed-for-lunch': ((0, 0), 'KnockedOut', 3, 16, 5, (0, 0, 4.7), 10.6, 1.3),
    'gold': ((3, 0), 'Idle', 3.4, -14, 3, (0, 0, 10.2), 18.4, 1.1), 'vault': ((2, 0), 'Idle', 0, -40, 4, (2.6, 0, 7.4), 9.4, 1.2), 'register': ((5, 0), 'PayOut', .5, 24, 4, (-3.4, 0, 9.6), 9.5, 1.), 'umbrella': ((5, 0), 'Idle', 0, 10, -6, (0, 0, 20.8), 9.6, 1.4), 'dividend-day': ((6, 0), 'Laugh', .2, -12, 4, (0, 0, 18.2), 14.4, 1.),
    'window': ((0, 3), 'Shark_Bite', 0, 12, 2, (0, 0, 5.6), 7.4, 1.35), 'cash-machine': ((0, 4), 'Idle', 0, 20, 4, (-2.0, 0, 3.0), 4.4, 1.), 'pilot-fish': ((0, 5), 'Idle', 0, -14, 7, (.6, 0, 2.3), 5.6, 1.5), 'office': ((0, 6), 'Shark_Bite', 0, 24, 3, (0, 0, 16.6), 6.6, 1.2), 'reception': ((0, 6), 'Idle', 0, 8, 5, (0, 0, 5.2), 11.4, 1.),
    'shark-front': ('X_Shark', 'Shark_Walk', .08, 24, 4, (0, 0, 2.35), 5.4, .9), 'shark-bites': ('X_Shark', 'Shark_Bite', .6, 34, 3, (0, 0, 2.45), 5.4, 1.), 'shark-back': ('X_Shark', 'Shark_Walk', .4, 214, 8, (0, 0, 2.35), 5.4, .9)}


def jpg(raw):
    'smaller than 400 KB, for Git'
    from PIL import Image
    im = Image.open(raw).convert('RGB'); q = 93; out = st.HERE + '/../renders/' + NAME + '.jpg'; os.makedirs(os.path.dirname(out), exist_ok=True)
    while True:
        im.save(out, quality=q, subsampling=0, progressive=True, optimize=True)
        if os.path.getsize(out) < 395000 or q < 60: break
        q -= 3
    print('JPG', out, os.path.getsize(out), 'quality', q)


def cam(loc, target, lens, h, sc=None):
    raw = os.path.join(st.WORK, NAME + '.png'); st.shoot(raw, loc, target, lens, (WIDTH, int(WIDTH * h)), sc)
    if BIG: jpg(raw)


def at(clip, t, m=None): return moves.pose(g, clip, t, m)


if NAME in CLOSE or NAME == 'loose':
    bpy.ops.wm.read_factory_settings(use_empty=True); g = st.model(); s = bpy.context.scene; st.cycles(s, SPP)
    prof = [(-160, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / 24 for k in range(25)]] + [(90, 260)]; me = bpy.data.meshes.new('floor')           # floor and wall in one sweep, so there is no horizon
    me.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('floor', me); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.36, .47, .58, 1); p.inputs['Roughness'].default_value = .95; me.materials.append(m)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .12

    def lamp(kind, loc, energy, size, color):
        q = bpy.data.lights.new('l', kind); q.energy = energy; q.color = color; o = bpy.data.objects.new('l', q); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(aim_at) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
        if kind == 'SUN': q.angle = size
        else: q.size = size
    if NAME == 'loose':
        aim_at = (0, 0, 1.2); tower = lambda n, x, yaw=0, k=1, y=0: st.tower(g, 0, 0, (x, y, 0), yaw, scale=k, names=[n])
        tower('X_Sack', -2.7, 12, 1.4); tower('X_Coupon', .1, -8, 1.); tower('X_Contract', 2.7, -20, 1.5); size, el, wh = 3.5, 6, 2.1
    else:
        m, clip, t, yaw, el, aim_at, size, wh = CLOSE[NAME]; q, sh, hi = at(clip, t, m)
        if isinstance(m, str): st.tower(g, 0, 0, (0, 0, 0), yaw, q, names=[n for n in g['P'] if n.startswith(m)])
        else: st.tower(g, *m, (0, 0, 0), yaw, q, sh, hi)
    lamp('SUN', (-9, -14, 16), 3.1, .12, (1, .93, .82)); k = size; lamp('AREA', V(aim_at) + V((k, -.9 * k, .3 * k)), 26 * k * k, k, (.72, .86, 1)); lamp('AREA', V(aim_at) + V((.4 * k, 1.1 * k, 1.1 * k)), 40 * k * k, k, (1, .84, .7))
    d = size * 3.6; a = radians(el); cam((aim_at[0], -d * cos(a) - 0, aim_at[2] + d * sin(a)), aim_at, 36 * 3.6 / wh, 1 / wh, s); sys.exit()

# ───────── on the beach ─────────
t = open(ART + '/lightning-tower/source/stage.py', encoding='utf8').read(); t = t[t.index('with bpy.data.libraries.load(ART+'):t.index('def tower(')]; a = t.index('p=bpy.context.preferences'); b = t.index("s.cycles.device='GPU'"); t = t[:a] + t[b:].split('\n', 1)[1]
B = bpy.data.objects; exec(compile(t, 'beach', 'exec')); g = st.model(); st.cycles(s, SPP); random.seed(43); root.location = (0, -400, 0); FONT = ART + '/icons/source/BowlbyOne-Regular.ttf'


def car(x, y, a): root.location = (x, y, 0); root.rotation_euler.z = radians(a)


def wide():
    ribbon('Strand2', [((x, -170, -.013), (x, -59.5, -.013)) for x in range(-80, 81, 4)], sand, stage); lights((.80, -.34, .62), ((-22, -34, 32), 5200, 16), ((14, 18, 30), 5200, 12)); s.view_settings.exposure = -.36


def number(x, y, text, size=2.8):
    c = bpy.data.curves.new('n', 'FONT'); c.body = text; c.size = size; c.extrude = .12; c.bevel_depth = .05; c.align_x = 'CENTER'; f = os.environ.get('FONT', FONT)
    if os.path.exists(f): c.font = bpy.data.fonts.load(f, check_existing=True)
    o = bpy.data.objects.new('n', c); s.collection.objects.link(o); o.location = (x, y, .04); o.rotation_euler = (radians(80), 0, 0); c.materials.append(bpy.data.materials.get('Navy') or bpy.data.materials[col('Navy', '203648')])


if NAME == 'hero':
    bloom(); beach(); lights(); backdrop(); palm(-13.5, 6.4, 10.3, 2.7); palm(14.5, 6.0, 8.2, -1.8); rocks(-14.5, 7); rocks(15, 6.5); s.view_settings.exposure = -.45
    q, sh, hi = at('Idle', .6); st.tower(g, 0, 0, (.6, 0, 0), -14, q, sh, hi); car(-8.2, -5.2, 24); loc = (-8, -27.5, 2.7); stage.rotation_euler.z = atan2(loc[0], -loc[1]); cam(loc, (-.9, -.3, 6.75), 35, .68, s)
if NAME == 'beside':                            # next to a tower that is finished already
    bloom(); beach(20, 70); lights((.80, -.34, .62), ((-14, -22, 24), 3600, 12), ((9, 12, 22), 3900, 9)); backdrop(120, 60, (10, 1, 7), 100, 20, (5, 1, 5)); palm(-23, 9, 13, 2.7); palm(23, 9, 12, -2.4); s.view_settings.exposure = -.42
    q, sh, hi = at('Idle', 1.8); st.tower(g, 0, 0, (-8.2, 0, 0), 10, q, sh, hi); J = json.load(open(ART + '/whirlpool-tower/parts.json'))['when']
    with bpy.data.libraries.load(ART + '/whirlpool-tower/whirlpool-tower.blend') as (x, y): y.objects = x.objects
    o2 = bpy.data.objects.new('Gurgle', None); s.collection.objects.link(o2); o2.location = (8.4, 0, 0); o2.rotation_euler.z = radians(-12)
    for o in y.objects:
        if o.name.split('.')[0].startswith('X_'): continue
        s.collection.objects.link(o)
        if not o.parent: o.parent = o2
        if o.animation_data: o.animation_data.use_nla = False
        o.hide_render = '00' not in J[o.name.split('.')[0]]
    car(0, -9, 14); cam((0, -52, 4.6), (0, 0, 7.3), 43, .56, s)
if NAME in ('savings', 'shark'):
    gap = 19.5; bloom(); beach(26, 95, 500, (44, -22, 8), 200, 70); backdrop(150, 75, (13, 1, 9), 125, 28, (7, 1, 6)); wide(); clips = [('Idle', .6), ('Idle', 1.7), ('Laugh', .2), ('Idle', 3.4), ('Idle', .6), ('Laugh', .2)]
    for i in range(6):
        x = (i - 2.5) * gap; m = (i + 1, 0) if NAME == 'savings' else (0, i + 1); q, sh, hi = at(*clips[i], m); st.tower(g, *m, (x, 0, 0), -x * .30, q, sh, hi); number(x * .88, -20, str(i + 1))
    for x, y, h, l in ((-66, 20, 15, 3), (66, 21, 14, -3), (-26, 30, 11, 1.5), (25, 32, 11, -1.5)): palm(x, y, h, l)
    cam((0, -150, 7.5), (0, 0, 12.4), 43.5, .27, s)
if NAME == 'moves':
    bloom(); beach(26, 95, 500, (44, -22, 8), 200, 70); backdrop(150, 75, (13, 1, 9), 125, 28, (7, 1, 6)); wide()
    for i, (c, t) in enumerate((('Collect', .3), ('Laugh', .22), ('Snap', .6), ('PayOut', .97), ('Closed', 2.6), ('Sleep', 2), ('KnockedOut', 3))):
        x = (i - 3) * 15.6; q, sh, hi = at(c, t); st.tower(g, 0, 0, (x, 0, 0), -x * .2 - 4, q, sh, hi)
        if c == 'PayOut': st.tower(g, 0, 0, (x + 4.6, -9.5, 8.2), 20, scale=1.25, names=['X_Sack'])
    cam((0, -150, 7), (0, 0, 7.2), 47, .20, s)
if NAME == 'pile':                              # empty, the four sizes, and nearly shut
    bloom(); beach(26, 95, 500, (44, -22, 8), 200, 70); backdrop(150, 75, (13, 1, 9), 125, 28, (7, 1, 6)); wide()
    for i in range(6):
        x = (i - 2.5) * 15.2; q, sh, hi = at('Idle', .3) if i < 5 else at('Closed', 0); names = [n for n in g['visible'](0, 0) if 'Pile' not in n] + ([f'CL_Pile_{min(i, 4)}'] if i else []); st.tower(g, 0, 0, (x, 0, 0), -x * .3, q, sh, hi, names=names)
    cam((0, -150, 13), (0, 0, 7.2), 54, .21, s)
if NAME == 'pile-far':                          # the same five, 60 m from the driver's eye
    bloom(); beach(26, 95, 500, (44, -22, 8), 200, 70); backdrop(150, 75, (13, 1, 9), 125, 28, (7, 1, 6)); wide()
    for i in range(5):
        a = (i - 2) * .235; q, sh, hi = at('Idle', .3); names = [n for n in g['visible'](0, 0) if 'Pile' not in n] + ([f'CL_Pile_{i}'] if i else []); st.tower(g, 0, 0, (60 * sin(a), 60 * cos(a) - 60, 0), -degrees(a), q, sh, hi, names=names)
    cam((0, -60, 1.75), (0, 0, 7), 25, .30, s)
if NAME == 'distance':                          # full, lighter and lightest
    bloom(); beach(26, 95, 500, (44, -22, 8), 200, 70); backdrop(150, 75, (13, 1, 9), 125, 28, (7, 1, 6)); wide(); full = dict(g['P'])
    for i, k in enumerate(('', '-lod1', '-lod2')):
        if k:
            with bpy.data.libraries.load(st.HERE + '/../bank-tower%s.blend' % k) as (x, y): y.objects = x.objects
            for o in y.objects: g['P'][o.name.split('.')[0]] = o; 
        for j, m in enumerate(((0, 0), (5, 2))): st.tower(g, *m, ((i - 1) * 18 + (j - .5) * 56, 0, 0), 0)
    cam((0, -170, 9), (0, 0, 11.6), 53, .26, s)
