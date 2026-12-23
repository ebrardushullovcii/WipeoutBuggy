"""Large pictures on plain sand, with the finished characters in the saved clips.

python pictures.py guilty|carry|wrestling|versions|tower-versions|snow-globe|car-wash|free-samples [percent] [samples]      -> ../work/<name>.png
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

FIVE = ('tower-breaker', 'crowd-carrier', 'car-hunter', 'kite-surfer', 'small-surfer')
BOSSES = {'board-giant': (7.4, 17), 'surf-van': (5.6, 16), 'kite-captain': (5.4, 12.5), 'shark-rider': (4.2, 15.5), 'surfer-king': (8.6, 20.5)}      # height of the middle, height of the picture


def gone(a):
    for o in [a.arm] + a.meshes: o.hide_render = True
    a.stand((0, 500, 0))


def boss_row(clip, moments, hang=None):
    im = []
    for who, (z, big) in BOSSES.items():
        a = Actor(who)
        t, az = moments[who]
        moment((a, clip, t))
        if hang: hang(a)
        camera(s, (0, -.8, z), big, az, .13, **size(480, 560))
        im.append(shot(s))
        gone(a)
    return im


if WHAT == 'snow-globe':
    g = small_globe()
    up, down = [], []
    for who, t, q in (('tower-breaker', 6, 26), ('crowd-carrier', 2, 13), ('car-hunter', 0, 12), ('kite-surfer', 2, 26), ('small-surfer', 5, 41)):
        a = Actor(who)
        k = J['snow-globe']['globe_scale'][who]
        g.at(shift((0, 0, -90)))
        a.stand((0, 0, 40))
        moment((a, 'Shaken', t))
        a.arm.rotation_euler = (radians({'tower-breaker': 150, 'crowd-carrier': 118, 'car-hunter': 160, 'kite-surfer': 128, 'small-surfer': 172}[who]), radians(24), radians(150 if who == 'small-surfer' else 0))
        camera(s, (0, 0, 40), 3.3 * k, -34, .0, **size(480, 480))
        up.append(shot(s))
        a.stand((0, 0, 0), 0)
        moment((a, 'Trapped', q))
        g.at(Matrix.Scale(k, 4))
        camera(s, (0, 0, 1.54 * k), 3.5 * k, -24, .12, **size(480, 560))
        down.append(shot(s))
        gone(a)
    sheet(down + boss_row('Souvenir', {'board-giant': (92, -30), 'surf-van': (18, -34), 'kite-captain': (64, -26), 'shark-rider': (40, -52), 'surfer-king': (24, 24)}, lambda a: g.on(a, J['snow-globe']['souvenir_globe'][a.who])), 5, OUT + '/snow-globe.png')
    sheet(up, 5, OUT + '/shaken.png')

if WHAT == 'car-wash':
    f = foam_hat()

    def hat(a):
        if a.who in J['car-wash']['foam']: f.on(a, J['car-wash']['foam'][a.who])
        else: f.at(shift((0, 0, -90)))
    im = []
    for who, t, z, big in (('tower-breaker', 6, 1.4, 3.6), ('crowd-carrier', 6, 2.35, 5.7), ('car-hunter', 5, 1.35, 4.6), ('kite-surfer', 5, 2.5, 6.6), ('small-surfer', 5, .62, 2.0)):
        a = Actor(who)
        moment((a, 'Scrubbed', t))
        hat(a)
        camera(s, (0, -.2, z), big, -30, .16, **size(480, 560))
        im.append(shot(s))
        gone(a)
    sheet(im + boss_row('Wash', {'board-giant': (6, 32), 'surf-van': (43, -34), 'kite-captain': (6, 24), 'shark-rider': (6, 34), 'surfer-king': (10, 24)}, hat), 5, OUT + '/car-wash.png')

if WHAT == 'free-samples':
    c, tongue = sample(), Actor('SurferTongue')
    rows = [[], [], []]
    for who, z, big in (('tower-breaker', 1.5, 3.9), ('crowd-carrier', 2.1, 5.3), ('car-hunter', 1.75, 6.4), ('kite-surfer', 2.5, 6.6), ('small-surfer', 1.2, 3.3)):
        a = Actor(who)
        far = J['free-samples']['stands_from'][who]['sample_cone']
        for row, clip, t in ((0, 'Lick', 13), (1, 'LickStuck', 45), (2, 'LickStuck', 86)):
            c.at(shift((0, -far, 0)))
            c.parts[1].hide_render = row == 0                     # not frozen yet
            moment((a, clip, t), (tongue, 'Tongue_%s_%s' % (clip, who), t))
            camera(s, (0, -far * .46, z), big, -62, .10, **size(480, 440))
            rows[row].append(shot(s))
        gone(a)
    for o in c.parts + tongue.meshes: o.hide_render = True
    sheet(sum(rows, []), 5, OUT + '/free-samples.png')
    sheet(boss_row('Refuse', {'board-giant': (27, 12), 'surf-van': (20, -30), 'kite-captain': (30, 20), 'shark-rider': (26, -4), 'surfer-king': (26, 14)}), 5, OUT + '/refuse.png')

if WHAT == 'tower-versions':                                        # the three towers with the desert's and the dam's enemies
    g, f, c, tongue, away = small_globe(), foam_hat(), sample(), Actor('SurferTongue'), shift((0, 0, -90))
    im = []
    for place in ('desert', 'dam'):
        for who, z, big in (('tower-breaker', 1.4, 4.2), ('crowd-carrier', 2.1, 5.9), ('kite-surfer', 2.5, 7.0), ('small-surfer', .8, 2.6)):
            old = WHO[who]
            WHO[who] = ('more-enemies-%s/%s-%s.blend' % (place, who, place),) + old[1:]
            a = Actor(who)
            WHO[who] = old
            k, far = J['snow-globe']['globe_scale'][who], J['free-samples']['stands_from'][who]['sample_cone']
            for clip, t in (('Trapped', 13), ('Scrubbed', 6), ('LickStuck', 45)):
                for x in (g, f, c): x.at(away)
                tongue.stand((0, 0, 0 if clip == 'LickStuck' else -90))
                moment((a, clip, t), (tongue, 'Tongue_LickStuck_' + who, 45))
                at, high, az = (0, -.2, z), big, -26
                if clip == 'Trapped': g.at(Matrix.Scale(k, 4)); at, high = (0, 0, 1.54 * k), 3.6 * k
                if clip == 'Scrubbed': f.on(a, J['car-wash']['foam'][who])
                if clip == 'LickStuck': c.at(shift((0, -far, 0))); at, high, az = (0, -far * .45, z), big * 1.2, -62
                camera(s, at, high, az, .12, **size(360, 380))
                im.append(shot(s))
            gone(a)
    sheet(im, 6, OUT + '/tower-versions.png')
