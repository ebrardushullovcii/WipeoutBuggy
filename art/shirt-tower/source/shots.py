"""Finished pictures on the beach. python shots.py hero|team|star|moves|distance|shapes [width] [samples]
Borrows the beach, palms and light of the lightning tower's stage, so all towers stand in the same place."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A_ = sys.argv[1:]; NAME = A_[0]; WID = int(A_[1]) if len(A_) > 1 else 800; SPP = int(A_[2]) if len(A_) > 2 else 16
import stage as st, moves
from kit import *
OUT = os.path.join(st.HERE, '..', 'work', 'shot_'); FONT = st.ART + '/screens/fonts/BowlbyOne-Regular.ttf'
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
t = open(st.ART + '/lightning-tower/source/stage.py').read(); ART = st.ART
t = t[t.index('with bpy.data.libraries.load(ART+'):t.index('def tower(')]; a = t.index("p=bpy.context.preferences"); b = t.index("s.cycles.device='GPU'"); t = t[:a] + t[b:].split('\n', 1)[1]
exec(compile(t, 'beach', 'exec')); bpy.context.window.scene = s; g = st.model(); st.cpu(s, SPP); random.seed(43)


def num(x, y, txt, size=2.3):
    c = bpy.data.curves.new('n', 'FONT'); c.body = txt; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = size; c.extrude = .12; c.bevel_depth = .05; c.align_x = 'CENTER'; o = bpy.data.objects.new('n', c); s.collection.objects.link(o); o.location = (x, y, .04); o.rotation_euler = (radians(80), 0, 0); c.materials.append(bpy.data.materials.get('Navy') or bpy.data.materials[col('Navy', '203648')])


def cam(name, loc, tgt, lens, h, follow=False):
    if follow: stage.rotation_euler.z = atan2(loc[0], -loc[1])
    st.shoot(OUT + name + '.png', loc, tgt, lens, (WID, int(WID * h)), s)


def wide(): ribbon('Strand2', [((x, -170, -.013), (x, -59.5, -.013)) for x in range(-80, 81, 4)], sand, stage); lights((.80, -.34, .62), ((-22, -34, 32), 5200, 16), ((14, 18, 30), 5200, 12)); s.view_settings.exposure = -.36
def car(x, y, a): root.location = (x, y, 0); root.rotation_euler.z = radians(a)
def far(): bloom(); beach(26, 95, 500, (44, -22, 8), 200, 70); backdrop(150, 75, (13, 1, 9), 125, 28, (7, 1, 6)); wide()


root.location = (0, -400, 0)
if NAME == 'hero':
    bloom(); beach(); lights(); backdrop(); palm(-15.5, 6.4, 10.34, 2.74); palm(15, 6.0, 8.2, -1.8); rocks(-14.5, 7); rocks(15, 6.5)
    p, sh, hi = moves.pose(g, 'Idle', .30); st.tower(g, 0, 0, (0, 0, 0), -60, p, sh, hi); car(-7.9, -5.2, 24); cam('hero', (-11.5, -27, 2.6), (-.9, -.3, 7.3), 34, .75, True)
if NAME in ('team', 'star'):
    gap = 18.4; far(); clip = [('Idle', .30), ('Idle', 2.8), ('Fire', .66), ('Goal', .36), ('Idle', .30), ('Wave', .2)] if NAME == 'team' else [('Idle', .3), ('Idle', 2.8), ('Idle', .30), ('Fire', .56), ('Idle', 2.8), ('Idle', .3)]
    for i in range(6):
        x = (i - 2.5) * gap; c, q = clip[i]; p, sh, hi = moves.pose(g, c, q); st.tower(g, *((i + 1, 0) if NAME == 'team' else (0, i + 1)), (x, 0, 0), -x * .28 + 9, p, sh, hi); num(x * .85, -24, str(i + 1), 2.6)
    car(-1.5 * gap - 9.2, -10.5, 30); cam('path-' + NAME, (0, -160, 7.5), (0, 0, 10.6), 48.5, .27)
if NAME == 'moves':
    far(); L = [((0, 0), 'Idle', 1.0), ((0, 0), 'Fire', .40), ((0, 0), 'Fire', .56), ((0, 0), 'Goal', .36), ((0, 0), 'KnockedOut', 1.2), ((0, 0), 'KnockedOut', 3.4)]
    for i, (m, c, q) in enumerate(L):
        x = (i - 2.5) * 16.6; p, sh, hi = moves.pose(g, c, q); st.tower(g, *m, (x + (2 if q == 3.4 else 0), 0, 0), -x * .2 + (-14 if c == 'Fire' else 6), p, sh, hi)
        if (c, q) == ('Fire', .56): o = bpy.data.objects.new('fly', g['P']['X_Shirt_Roll'].data); s.collection.objects.link(o); o.location = (x - 5.2, -10, 15.4); o.rotation_euler = (.5, .4, 1.1)
    cam('moves', (1.5, -150, 7), (1.5, 0, 7.6), 49.5, .20)
if NAME == 'distance':                             # full, lighter, lightest
    far()
    for i, k in enumerate(('', '-lod1', '-lod2')):
        if k:
            with bpy.data.libraries.load(D + '/shirt-tower%s.blend' % k) as (x, y): y.objects = x.objects
            for o in y.objects: g['P'][o.name.split('.')[0]] = o
        for j, m in enumerate(((0, 0), (6, 2))): st.tower(g, *m, ((i - 1) * 18.4 + (j - .5) * 57, 0, 0), 0)
    cam('distance', (0, -175, 9), (0, 0, 11), 52, .25)
if NAME == 'neighbors':                            # next to two towers that are already in the game
    far()
    for f, x, yaw in (('lighthouse-tower/lighthouse-tower', -17.5, 8), ('decoy-tower/decoy-tower', 17.5, -14)):
        with bpy.data.libraries.load(ART + '/%s.blend' % f) as (a, b): b.objects = a.objects
        e = bpy.data.objects.new('stand', None); s.collection.objects.link(e); e.location = (x, 0, 0); e.rotation_euler.z = radians(yaw)
        for o in b.objects:
            if o.type in ('LIGHT', 'CAMERA'): continue
            s.collection.objects.link(o); o.animation_data_clear()
            if not o.parent: o.parent = e
    p, sh, hi = moves.pose(g, 'Idle', .3); st.tower(g, 0, 0, (0, 0, 0), -16, p, sh, hi); car(-8.5, -9, 30); palm(-30, 14, 11, 2); palm(31, 13, 10, -2); cam('neighbors', (-4, -66, 4), (0, 0, 8.6), 46, .42)
if NAME == 'shapes':                               # tier 6 of both paths, black and in color: can you tell them apart
    far()
    for i, m in enumerate(((0, 0), (3, 0), (6, 0), (0, 3), (0, 6))): st.tower(g, *m, ((i - 2) * 20, 0, 0), 14)
    cam('shapes', (0, -160, 7.5), (0, 0, 12), 50, .34)
