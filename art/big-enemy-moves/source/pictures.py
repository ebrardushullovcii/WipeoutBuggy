"""Large pictures on plain sand, with the finished characters in the saved clips.

python pictures.py guilty|carry|wrestling|versions [percent] [samples]      -> ../work/<name>.png
"""
from look import *

WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['guilty', '100', '24'][len(sys.argv) - 1:])[:3]
OUT = HOME + '/work'
os.makedirs(OUT, exist_ok=True)
s = fresh()
J = __import__('json').load(open(HOME + '/moves.json'))
light(s, samples=int(SAMPLES))


def size(w, h): return dict(w=int(w * int(PERCENT) / 100), h=int(h * int(PERCENT) / 100))


if WHAT == 'guilty':                                                # two moments of each: ashamed, and looking up to see whether he's still writing
    im = []
    for who, frame, az, at, big in (('tower-breaker', 27, -24, 1.25, 3.9), ('crowd-carrier', 27, -20, 1.75, 5.0), ('car-hunter', 27, -32, 1.75, 5.6), ('small-surfer', 0, -30, .8, 2.3), ('kite-surfer', 27, -30, 2.35, 6.6)):
        a = Actor(who)
        for t in (frame, 51):
            moment((a, 'Guilty', t))
            camera(s, (0, -.1, at), big, az, .16, **size(480, 660))
            im.append(shot(s))
        for o in [a.arm] + a.meshes: o.hide_render = True
        a.stand((0, 500, 0))
    n = len(im) // 2
    sheet([im[i * 2] for i in range(n)] + [im[i * 2 + 1] for i in range(n)], n, OUT + '/guilty.png')

if WHAT == 'carry':
    g, c = Actor('muscle'), Actor('crowd-carrier')
    im = []
    p = V(J['carry']['release_point'])
    for gc, cc, t in (('Grab_Carrier', 'Grabbed', 8), ('Grab_Carrier', 'Grabbed', 19), ('Grab_Carrier', 'Grabbed', 25), ('CarryRun_Carrier', 'Carried', 18), ('Toss_Carrier', 'Flying', 31), ('Toss_Carrier', '', 72)):
        q = (t - 24) / 30
        c.stand(p + V((0, -9 * q, 6 * q - 4.9 * q * q)) if cc == 'Flying' else (0, 0, 0 if cc else -50))
        moment((g, gc, t), (c, cc or 'Flying', (t - 24) % 26 if cc in ('Flying', '') else t))
        camera(s, (0, -1.1 if cc != 'Flying' else -1.9, 2.15 if cc != 'Flying' else 3.0), 6.2 if cc != 'Flying' else 7.4, -38, .10, **size(800, 720))
        im.append(shot(s))
    sheet(im, 3, OUT + '/carry.png')

if WHAT == 'wrestling':
    h = Actor('hunk')
    im = []
    for who, t, az, z, big in (('board-giant', 63, 52, 6.2, 14.5), ('board-giant', 63, -48, 6.2, 14.5), ('surf-van', 48, 55, 4.8, 17), ('kite-captain', 33, 48, 6.9, 14), ('shark-rider', 63, 55, 4.2, 16.5), ('surfer-king', 78, 42, 8.2, 20.5)):
        far = J['wrestling']['away'][who]
        a = Actor(who)
        h.stand((0, -far, 0), 180)
        moment((h, 'Hunk_Wrestle', t), (a, 'Wrestled', t))
        camera(s, (0, -far * .42, z), big, az, .13, **size(800, 720))
        im.append(shot(s))
        for o in [a.arm] + a.meshes: o.hide_render = True
        a.stand((0, 500, 0))
    sheet(im, 3, OUT + '/wrestling.png')

if WHAT == 'versions':                                              # the desert's and the dam's enemies have the same skeletons
    im = []
    for place in ('desert', 'dam'):
        for who, z, big in (('tower-breaker', 1.3, 3.9), ('crowd-carrier', 1.9, 5.3), ('kite-surfer', 2.4, 6.9), ('small-surfer', .85, 2.4)):
            old = WHO[who]
            WHO[who] = ('more-enemies-%s/%s-%s.blend' % (place, who, place),) + old[1:]
            a = Actor(who)
            WHO[who] = old
            moment((a, 'Guilty', 27))
            camera(s, (0, 0, z), big, -26, .15, **size(480, 560))
            im.append(shot(s))
            for o in [a.arm] + a.meshes: o.hide_render = True
            a.stand((0, 500, 0))
    sheet(im, 4, OUT + '/versions.png')
