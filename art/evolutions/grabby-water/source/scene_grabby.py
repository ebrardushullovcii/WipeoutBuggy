"""Grabby Water has just raked a heap of surfers up to the car. Run by stage.py. LEVEL5=1 shows today's personal wave from the same camera, READY=1 the hands before they grab."""
GW = HOME + '/grabby-water.blend'; WE = AR + '/weapons-and-items/weapons.blend'
LEVEL5, READY = os.getenv('LEVEL5'), os.getenv('READY')
stretch(3, 430, back=10.4, side=2.6, up=7.8, look=(8, .4, 1.5))
with D.libraries.load(HOME + '/surfer-dizzy.blend') as (x, y): y.actions = ['Surfer_Dizzy', 'Surfer_Grabbed']
look('kip', 'Run', 1)                                   # fills the list of clips
_ac.update({a.name: a for a in y.actions})
q = random.Random(5); up = Matrix.Rotation(pi, 4, 'Z')
for n in ('Wave_L', 'Wave_R', 'WaveTap_L_Body', 'WaveTap_R_Body', 'WaveTap_L_Hot', 'WaveTap_L_Cold', 'WaveTap_R_Hot', 'WaveTap_R_Cold'):
    o = lib(WE)[n]
    if 'Tap' in n: s_ = 1 if '_L' in n else -1; M = CM @ Matrix.Translation((s_ * 1.12, .02, .72)) @ (Matrix() if 'Body' in n else o.matrix_local)
    else: M = CM @ Matrix.Translation((0, 0, .02))
    place(o.data, M)
to = lambda x, y, z=0: (lambda p: on(p.x, p.y, z))(CM @ V((x, y, 0)))
HOLES, HERO = [(0, 0, 4.4)], []
if LEVEL5:          # riders on the crest, as in the picture of the weapon
    for n in ('L1', 'L2', 'L3', 'R1', 'R2', 'R3'):
        e = lib(WE)['RideSpot_' + n]; p = CM @ e.matrix_local.translation; kid(Matrix.Translation(p) @ Matrix.Rotation(face_(a2 + pi) + (.6 if 'L' in n else -.6), 4, 'Z'), 'Surfer_StadiumWave', 1 + q.randrange(24))
else:
    clip_, fr = ('Hands_Ready', 9) if READY else ('Hands_Grab', 52); place(still(GW, 'GrabbyWater_Mesh', clip_, fr), CM)
    if not READY:
        HOLES.append((6.6, 0, 4.4)); k = 0
        spots = [(-2.6, -4.9, 0), (-1.5, -4.6, 0), (-.45, -4.7, 0), (.65, -4.6, 0), (1.7, -4.7, 0), (2.7, -5.0, 0), (-2.0, -5.6, .30), (-.95, -5.3, .60), (.15, -5.35, .70), (1.2, -5.35, .60), (2.1, -5.7, .30), (-1.35, -6.0, 1.10), (-.25, -6.0, 1.40), (.85, -6.05, 1.15), (.15, -5.8, 2.15)]
        for i, (x_, y_, z_) in enumerate(spots):
            p = to(x_, y_, z_); lying = i in (3, 6, 13); M = facing(p, CAM, yaw=q.uniform(-34, 34), pitch=q.uniform(-6, 6), roll=q.uniform(-12, 12)); f = 1 + (i * 11) % 48; kid(M, 'Surfer_Swatted' if lying else 'Surfer_Dizzy', f)
            if not lying and i in (0, 5, 8, 11, 14): place(still(GW, 'DizzyRing_Mesh', 'Dizzy_Loop', f), Matrix.Translation(p + Z * 1.62) @ Matrix.Scale(.95, 4))
        HERO.append((to(0, -6.2, 1.4), 1.6))
crowd(150, HOLES, HERO, near=11.5 if not (LEVEL5 or READY) else 8, far=62)
HI = on(*(j - d2 * 6).xy, 0)
NAME = 'level-5' if LEVEL5 else 'grabby-water-ready' if READY else 'grabby-water'
views(NAME, high=30)
