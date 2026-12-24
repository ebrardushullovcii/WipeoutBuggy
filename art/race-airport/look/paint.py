"""The colours of the ground: spring meadows round the airport, the first frost at the third jump, and snow on the runway.

  python source/route.py && python source/land.py && python look/paint.py       writes look/ground.png, one pixel for every point of the ground

Only colours. How a car grips there comes from the plain race's colours, which place.py keeps in a second layer called Kind."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; os.chdir(HERE.parent); sys.path.insert(0, 'source')
from route import *
from scipy.ndimage import gaussian_filter
from PIL import Image
q = np.load('work/land.npz'); X, Y, Z, S, E = (q[k].astype(float) for k in 'xyzSE'); STEP = X[0, 1] - X[0, 0]


def noise(metres, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=Z.shape), metres / STEP, mode='wrap'); return n / n.std()


rgb = lambda c: np.array(list(bytes.fromhex(c))) / 255.; C = np.zeros((*Z.shape, 3)); A, B, C_, D = noise(26, 1), noise(9, 2), noise(3.5, 3), noise(1.4, 4); fine = .55 * C_ + .45 * D
gy, gx = np.gradient(gaussian_filter(Z, 1.), STEP); slope = np.hypot(gx, gy); hollow = ease(.2, 2.4, gaussian_filter(Z, 8) - Z); crest = ease(.2, 1.9, Z - gaussian_filter(Z, 8)); shade = ease(-.05, .35, gx * -.6 + gy * .5)


def dye(c, w=1.): C[:] += np.clip(np.asarray(w, float), 0, 1)[..., None] * (rgb(c) - C)


def local(p, xx=X, yy=Y): x0, y0, t0 = line(p); return (xx - x0) * cos(t0) + (yy - y0) * sin(t0), (xx - x0) * sin(t0) - (yy - y0) * cos(t0)      # metres past a station and to the right


# ---- Grass, as on the airport's map: mown in long stripes, cool in the hollows, lime on the crests, clover and dandelions in drifts
stripe = np.sin((Y + .25 * X + 17 * np.sin(X / 95 + .5) + 8 * np.sin(Y / 60 + 1.)) * pi / 9)
dye('8fd062'); dye('c0e468', .8 * ease(.0, 1.1, crest + .35 * A + .2 * fine)); dye('4db26c', .8 * ease(.1, .85, .55 * shade + .6 * hollow + .16 * A + .1 * C_)); dye('ecea7c', .5 * ease(.9, 1.9, A + .5 * crest + .25 * fine))
dye('d8f590', .5 * ease(-.12, .12, stripe) * ease(.55, .3, slope)); dye('4aa862', .34 * ease(.12, -.12, stripe) * ease(.55, .3, slope))
dye('ffa9c4', .24 * ease(1.25, 2.1, .9 * B + .7 * D) * ease(.5, .2, slope)); dye('ffe98a', .3 * ease(1.5, 2.3, -.8 * B + .8 * noise(1.4, 9)) * ease(.5, .2, slope))
dye('4fae83', .4 * ease(60, 130, E + 14 * B))
# ---- Paving: the forecourt with the check-in hall, the ground round the shop, and a stand under every parked plane
paved = lambda w, edge=1.2: (dye('bfae9f', ease(-edge * 2, 0, w + .5 * C_)), dye('eadcd2', ease(0, edge, w + .3 * C_)), dye('d6c4c4', .5 * ease(0, edge, w) * ease(.1, 1.2, B)))
paved(np.minimum.reduce([X + 64, 76 - X, 33 - abs(Y)])); l, u = local(cuts[0][0]); paved(np.minimum.reduce([l - 40, cutlen(0) - 40 - l, 17.5 - abs(u)]))
for p, v in ((190, 52), (300, 60), (at(8) + 60, 60), (at(8) + 110, -66)): l, u = local(p); r = 30 - np.hypot(l, u - v); dye('b7a9b4', ease(-3, 0, r + 1.3 * C_)); dye('a79ea9', .6 * ease(0, 3, r) * ease(.0, 1., B))
x0, y0, t0 = line(at(9)); r = np.hypot(X - (x0 - 50 * sin(t0)), Y - (y0 + 50 * cos(t0))); dye('eadcd2', ease(31, 28, r + .6 * C_)); dye('d6c4c4', .5 * ease(31, 28, r) * ease(.1, 1.2, B))
# ---- Beside the road: worn grass, then bare ground
dye('b9d27a', .7 * ease(7, 2, E + 1.2 * C_)); dye('d8bf9c', ease(3.2, 1.2, E + .9 * C_)); dye('cbb0a0', .5 * ease(1.6, .4, E + .5 * C_))
# ---- Cut earth where the land falls away
layer = .5 + .5 * np.sin(Z * 2.1 + .8 * A + .4 * C_); steep = ease(.75, 1.15, slope); dye('d99a72', steep); dye('f0bf92', steep * ease(.55, .8, layer)); dye('b9735c', steep * ease(.4, .15, layer))
# ---- Winter comes from the east: frost at the third jump, snow over the last hill
W = ease(-1.0, 1.0, (X - 1360) / 85 + .55 * A + .45 * B + .25 * C_ + .5 * crest - .35 * hollow - .25 * ease(.6, .3, slope) + .35); frost = ease(1130, 1330, X + 26 * A + 14 * B)
dye('cfe6cf', .55 * frost * ease(-.2, 1., fine + .4 * B)); snow = np.clip(W, 0, 1)
dye('f6f3fa', snow); dye('d5d3f2', snow * .75 * ease(.05, .85, .6 * shade + .5 * hollow + .12 * A)); dye('bcc8ee', snow * .55 * ease(.45, 1., .6 * shade + .5 * hollow)); dye('fff0ee', snow * .8 * ease(.1, 1., crest + .2 * A)); dye('e4e2f6', snow * .5 * ease(.0, .5, np.sin((X * .23 + Y * .97 + 5 * A) * .42) * .5 + .25 * C_))
cold = ease(1300, 1420, X); dye('9fb4dc', cold * steep * .8); dye('e6ecfa', cold * steep * .7 * ease(.45, .8, layer)); dye('e3dff2', snow * .7 * ease(2.4, .6, E + .7 * C_))
# ---- What lies in the four gaps: a pond of confiscated water, the bottom of the baggage chute, a ditch with ice, and deep snow
import land
for i, (p, _, _, _, gap) in enumerate(jumps):
    l, u = land.frame(p, X, Y); deep = float(grade(p + gap)) - land.BED[i]; wet = (abs(l - gap / 2) < gap / 2 + 20) * (abs(u) < land.REACH[i]) * ease(2.2, 1.1, Z - deep)
    dye(('45bfd0', '8f8794', '8fc3e8', 'c3cff2')[i], wet); dye(('8fe3e2', 'a79ea9', 'd9ecfb', 'eef1fd')[i], wet * .7 * ease(.1, 1.1, C_ + .4 * D)); dye(('f4f0dc', 'ffcb35', 'f3f8ff', 'f6f3fa')[i], .8 * (abs(l - gap / 2) < gap / 2 + 20) * (abs(u) < land.REACH[i]) * ease(.35, .1, abs(Z - deep - 1.75)) * (i != 1))
Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype('u1')).save('look/ground.png'); np.save('work/snow.npy', snow.astype('f4'))
print('ground', Z.shape, round(os.path.getsize('look/ground.png') / 1e6, 2), 'MB')
if len(sys.argv) > 1:                                                                        # a picture with light, to look at
    nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); sh = np.clip((-gx * -.62 - gy * .46 + .6) * nz, 0, 1)[..., None] * .75 + .35; im = np.clip(C * sh, 0, 1); im[E < -3] *= .72; Image.fromarray((im[::-1] * 255).astype('u1')).save('work/ground-lit.png')
