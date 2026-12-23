"""Large pictures on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png    LOD=1 or 2 shows the lighter versions"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'backdrop.py'), encoding='utf8').read())
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''
CL, DISCO = ROOT + '/conga-line.blend', ART + '/more-weapons/disco-ball.blend'
SURF, BREAK = ROOT + '/surfer-conga.blend', ROOT + '/breaker-conga.blend'
BIG = Matrix.Translation((0, 0, .954)) @ Matrix.Scale(4, 4) @ Matrix.Translation((0, 0, -.584))     # from the small drum to the big one
F = 44                                      # beat four: the kick
turned = lambda x, y, z, a=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(a), 4, 'Z')


def leader(M, f=F, clip_='Bandleader_Conga', arms=False):
    n = lambda k: k + (LOD or '_Mesh')
    add(CL, n('Bandleader'), clip_, f, M); add(CL, n('CongaDrum'), None, 1, M)
    if arms: add(CL, 'CongaDrum_RoofArms', None, 1, M)


def giant(M, f=F):
    """While the line dances: four times as big, on the flying drum"""
    add(CL, 'CongaStage' + (LOD or '_Mesh'), None, 1, M); add(CL, 'Bandleader' + (LOD or '_Mesh'), 'Bandleader_Conga', f, M @ BIG)


def line(M, n, first=True, big=(), f=F, gap=.70):
    """n dancers along +Y of M, all six looks. Everybody wears the small feathers"""
    y = 0
    for k in range(n):
        if k in big:
            y += 1.08; add(BREAK, 'Knuckles', 'Breaker_Conga', f, M @ turned(0, y, 0)); continue
        y += (1.0 if k - 1 in big else gap) if k else 0
        crowd_member(LOOKS[(k * 5 + 1) % 6], SURF, 'Surfer_Conga_First' if first and k == 0 else 'Surfer_Conga', f, M @ turned(0, y, 0), (CL, 'CongaPlume_Mesh'))


def bandleader(): leader(I4); return 14, 5, None, None, 1
def giant_stage(): giant(I4); return 14, 3, None, None, 1
def face(): leader(I4, 20); return 12, 2, (0, -.1, 2.05), 1.75, 1
def back(): leader(I4, 68); return 158, 8, None, None, 1
def dancers(): line(I4, 7, big=(3,)); return 58, 7, None, None, 1.6
def versus():
    """Left: the disco ball at level 5. Right: its evolution. The camera looks from behind the cars, so left is +X"""
    L, R = turned(8, 0, 0), turned(-6, 0, 0)
    car(L); car(R)
    for n in ('Disco_Shell', 'Disco_Body'): add(DISCO, n, 'Disco_Party', 10, L @ Matrix.Scale(1.7, 4) @ turned(0, 0, 0, 180))
    for n in ('Podium_Base', 'Podium_RoofArms'): add(DISCO, n, None, 1, L @ turned(-.80, .13, 2.0, 180))
    old = ART + '/more-weapons/surfer-actions.blend'
    q = random.Random(4)
    for k in range(13):
        a = tau * k / 13 + .2; r = 4.1 + 1.3 * (k % 2)
        crowd_member(LOOKS[k % 6], old, ('Surfer_Dance_Point', 'Surfer_Dance_Swim', 'Surfer_Dance_Twist')[k % 3], (13, 25, 7)[k % 3], turned(8 + r * cos(a), r * sin(a), 0, 180 + q.uniform(-40, 40)))
    add(CL, 'CongaDrum_Mesh', None, 1, R @ turned(-.80, .13, 2.0, 180)); add(CL, 'CongaDrum_RoofArms', None, 1, R @ turned(-.80, .13, 2.0, 180))
    giant(R @ turned(0, -5, 3.4, 180))                                           # 22 m ahead in the game, closer here
    # the line starts at the left rear wheel, passes the car and goes round in front of it
    follow([(-4.0, 2.3), (-3.1, 3.4), (-2.0, 3.0), (-1.6, 1.0), (-1.9, -1.6), (-3.2, -4.4), (-6.0, -6.0), (-9.4, -5.6), (-11.6, -3.4), (-12.4, -.4), (-13.6, 1.8), (-15.4, 2.0)], SURF, 'Surfer_Conga_First', 'Surfer_Conga', F, (CL, 'CongaPlume_Mesh'))
    return 180, 9, (-.8, 0, 7.4), 33, 1.5


run_views(globals(), ('bandleader', 'giant_stage', 'face', 'back', 'dancers', 'versus'))
