"""python run.py pictures [name ...]: each piece on its own, three sizes, and the evolution next to level 5, into work/"""
W5 = os.path.join(ART, 'more-weapons', 'fire-trail.blend'); ME = ROOT + '/frying-pan.blend'
WANT = [a for a in ARGS_ if not a.isdigit()]; PX = next((int(a) for a in ARGS_ if a.isdigit()), 1600); SPP = int(os.getenv('SPP', '40')); TILE = {}


def pan(r, x=0, y=0, turn=0): bring_in(ME, ['Pan_Mesh'], 'Pan_Size', round(1 + (r - R_MIN) / .5), T((x, y, 0), (0, 0, turn)))
def butter(x=0, y=0, turn=0, k=1, z=.28, c='Butter_Rest', f=9): bring_in(ME, ['Butter_Mesh'], c, f, T((x, y, z), (0, 0, turn), k))
def bubbles(P_, z=.28):
    for i, (x, y) in enumerate(P_): bring_in(ME, ['Sizzle_Mesh'], 'Sizzle_Loop', (3, 8, 13, 19)[i % 4], T((x, y, z), (0, 0, 70 * i), .9))
def kid(f, x, y, turn, z=.28): bring_in(ROOT + '/surfer-sizzle.blend', ['Kip'], 'Surfer_Sizzle', f, T((x, y, z), (0, 0, turn)))
def loop(r, x=0):
    """The fire trail of level 5, driven in a circle"""
    n = round(tau * r / 1.95)
    for i in range(n):
        a = tau * i / n; bring_in(W5, ['Trail_Blue'], None, 1, T((x + r * cos(a), r * sin(a), .01), (0, 0, degrees(a)), (.80, 1.05, 1)))
        if i % 2 == 0: bring_in(W5, ['Flame_Blue'], 'Flame_Dance', (1, 5, 9, 14, 18, 22)[i // 2 % 6], T((x + (r + .5) * cos(a), (r + .5) * sin(a), .03), (0, 0, 12 * sin(i))))


def whole(): pan(7, turn=62); butter(-.9, .8, 14, 1.05); bubbles(((-3, -1.6), (.2, -3.4), (2.6, -1.4), (3, 1.4), (1.2, 3))); kid(6, 2.6, .4, 12); kid(12, 1.2, -2.2, -16); kid(1, -2.4, -2.5, 20); return dict(az=20, el=27, aspect=1.5)
def fried(): pan(7, turn=62); butter(0, 0, 0, 1); return dict(az=14, el=15, target=(0, -.1, 1.15), view=4.9)
def handle(): pan(7); return dict(az=-86, el=48, target=(0, -10.7, 1.4), view=6.4, aspect=2.2)
def sizzling(): pan(7, turn=62); bubbles(((0, 0), (1.9, .7), (-1.8, .9))); kid(12, .3, 1.7, 8); kid(1, -1.5, -1.0, 14); return dict(az=10, el=18, target=(-.1, .4, 1.05), view=5.6)
def sizes():
    for r, x in ((4, -21), (8, -4.5), (14, 22)): pan(r, x, 0, 60); butter(x, 0, 0, .55 + .06 * r); kid(12, x + r * .45, -r * .3, 0)
    return dict(az=0, el=25, aspect=3)
def compare():
    loop(8.2, -11.6); loop(8.2, 11.6); pan(6.5, 11.6, 0, 40); butter(11.0, .6, 6, 1.05); bubbles(((9, -1.6), (11.8, -3.2), (14.4, -1.2), (14, 1.8), (9.4, 2.6))); kid(12, 13.6, .6, 0); kid(6, 9.2, -2.2, 10); kid(1, 12.6, -2.6, -8); return dict(az=0, el=30, aspect=2.7)
def clips():
    for i, (c, f) in enumerate((('Drop', 8), ('Drop', 10), ('Drop', 13), ('Rest', 9), ('Melt', 13), ('Melt', 21), ('Melt', 29))): butter(i * 5.2, 0, 0, 1, 0, 'Butter_' + c, f)
    return dict(az=10, el=16, aspect=3.4)
def surfer():
    for i, f in enumerate((1, 4, 7, 12, 16, 21)): bring_in(ROOT + '/surfer-sizzle.blend', ['Kip'], 'Surfer_Sizzle', f, T((i * 1.9, 0, 0), (0, 0, 25)))
    return dict(az=0, el=6, aspect=2.8)


for n in WANT or ('whole', 'fried', 'handle', 'sizzling', 'sizes', 'compare', 'clips', 'surfer'): s = fresh(); FLOOR = 0; k = globals()[n](); closeup('close-' + n, px=int(PX * 1.25) if k.get('aspect', 1) > 1.2 else PX, spp=SPP, **k)
