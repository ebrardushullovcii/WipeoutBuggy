"""Paints the colour map and the roughness/metal map of Walkabout. Needs Pillow and NumPy: python paint.py"""
import os

PAINT_HERE = os.path.dirname(os.path.abspath(__file__))
_shared = open(os.path.join(PAINT_HERE, '..', '..', 'joyride', 'source', 'paint.py'), encoding='utf8').read()
_own = os.path.abspath(__file__)
import sys
sys.path.insert(0, PAINT_HERE)              # this folder's regions, not Joyride's
import regions
exec(_shared[:_shared.index('# ---- everything below')])
exec(helpers[helpers.index('def eye('):] if 'def eye(' in helpers else '')


def blend_stack(q, colours):
    """A smooth ramp through a list of colours. q: 0 is the first, 1 the second and so on."""
    C_ = np.array([hx(c) for c in colours], float); i0 = np.clip(q.astype(int), 0, len(colours) - 2); f_ = (q - i0)[..., None]
    return C_[i0] * (1 - f_) + C_[i0 + 1] * f_


def stars(n, seed, where=lambda x, y: True, big=8, size=(.8, 2.8)):
    r = random.Random(seed); w, h = W / Z, H / Z
    for i in range(n):
        x, y = r.uniform(0, w), r.uniform(0, h)
        if not where(x, y): continue
        e = r.uniform(*size); ell(x, y, e, e, r.choice(['ffffff', 'ffe9a0', '9fe8ff', 'ffc4ee']))
    for i in range(big):
        x, y = r.uniform(12, w - 12), r.uniform(12, h - 12); e = r.uniform(5, 9)
        if where(x, y): poly([p for k in range(8) for p in [(x + (e if k % 2 == 0 else e * .24) * sin(k * pi / 4) * (1.5 if k % 4 == 0 else 1), y - (e if k % 2 == 0 else e * .24) * cos(k * pi / 4) * (1.5 if k % 4 == 0 else 1))]], 'fff2b0')


# ---- the pool from above: wet sand outside, foam on the lip, blue water, five foam arms winding in. The mouth covers the middle
canvas('pool', 'c78d55'); yy, xx = np.mgrid[0:H, 0:W] / Z; dx, dy = (xx - 512) / 500, (yy - 512) / 500; r_ = np.hypot(dx, dy); th = np.arctan2(dy, dx)
s_ = (th / tau * 5 + 1.35 * np.log(r_ + .05)) % 1.0; w_ = np.abs(s_ - .5) * 2
wob = .012 * np.sin(5 * th + 1) + .010 * np.sin(9 * th + 2)
q_ = np.interp(r_ + .05 * (w_ - .5) + wob, [0, .34, .44, .62, .80, .885, .93, 1.0], [0, .4, 1, 2, 3, 3.6, 5, 6]); im_ = blend_stack(q_, ('0a1a6a', '1240a0', '147cc8', '1fb4dc', '7ae8ee', 'e8c08a', 'c78d55'))
fine = np.abs(((th / tau * 15 + 4.05 * np.log(r_ + .05)) % 1.0) - .5) * 2                 # thin streaks between the arms
k_ = np.clip((fine - .90) / .06, 0, 1) * np.clip((r_ - .36) / .1, 0, 1) * np.clip((.86 - r_) / .06, 0, 1) * .55; im_ = im_ * (1 - k_[..., None]) + np.array([170, 240, 250.]) * k_[..., None]
k_ = np.clip((w_ - (.66 + .20 * (1 - r_))) / .05, 0, 1) * np.clip((.90 - r_ - wob) / .04, 0, 1); im_ = im_ * (1 - k_[..., None]) + np.array([236, 251, 255.]) * k_[..., None]
im = Image.fromarray(np.uint8(im_.clip(0, 255))); d = ImageDraw.Draw(im)
rs = random.Random(4)
for i in range(150): a, b_ = rs.uniform(0, tau), rs.uniform(.80, .90); e = rs.uniform(2, 9); ell(512 + 500 * b_ * cos(a), 512 + 500 * b_ * sin(a), e, e, rs.choice(['ffffff', 'e4f8ff', 'c8f0fb']))
rough_ = np.asarray(Image.fromarray(np.float32(np.interp(r_, [0, .80, .92, 1], [-.10, -.10, .55, .65]))).resize((1024, 1024)))
stamp('pool', .22, 0, 1.4, rmap=rough_)

# ---- its skin: the night sky that used to be at the bottom of the hole. u runs round with the front in the middle, v from the ground (0) to the lips (1)
canvas('skin', '241068'); yy, xx = np.mgrid[0:H, 0:W] / Z; v_ = 1 - yy / 512
cloud = np.asarray(Image.fromarray(np.float32(field(W // 4, H // 4, 40) * .5 + field(W // 4, H // 4, 90) * .6)).resize((W, H), Image.Resampling.BICUBIC))
seam_ = np.abs(2 * xx / 1024 - 1) ** 6; cloud = cloud * (1 - seam_) + np.roll(cloud, W // 2, 1) * seam_          # no seam at the back
q_ = np.interp(v_ + .05 * cloud, [0, .14, .26, .55, .85, 1.0], [0, .7, 1.6, 2.6, 3.6, 4]); im_ = blend_stack(q_, ('38c4e8', '2a78dc', '3c34b8', '5a34cc', '8a4fee', 'a868f8'))
im_ = im_ + np.clip(cloud, 0, 2)[..., None] * np.array([34, 8, 26.]) - np.clip(-cloud, 0, 2)[..., None] * np.array([18, 14, 10.])
im = Image.fromarray(np.uint8(im_.clip(0, 255))); d = ImageDraw.Draw(im)
rs = random.Random(8)
for i in range(46):                               # moons, big at the bottom and small near the lips
    x, y = rs.uniform(0, 1024), rs.uniform(20, 380); e = rs.uniform(7, 15) * (.7 + y / 420); px = im.getpixel((int(x * Z) % W, int(y * Z)))
    for k in (-1024, 0, 1024): ell(x + k, y, e * 1.15, e, mix(px, 'd8b4ff', .55)); ell(x + k + e * .22, y + e * .2, e * .80, e * .66, mix(px, 'b48cff', .42))
stars(420, 5, lambda x, y: y < 420, 26, (.7, 2.4))
for i in range(22):                               # foam that climbs up from the water
    x = i * 1024 / 22 + rs.uniform(-8, 8); h = rs.uniform(26, 92); w = rs.uniform(14, 26)
    for k in (-1024, 0, 1024): poly(bez((x + k - w * 1.7, 512), (x + k - w * .4, 500), (x + k - w * .3 + 16, 512 - h)) + bez((x + k - w * .3 + 16, 512 - h), (x + k + w * .7, 506 - h * .3), (x + k + w * 1.7, 512)), 'e8fafe')
rect(0, 500, 1024, 512, 'f4fdff')
stamp('skin', .26, 0, 1.6)

# ---- lips, glossy. u runs round the mouth, v across from the outer edge (0) to the inner one (1)
canvas('lips', 'ff4a5e'); yy, xx = np.mgrid[0:H, 0:W] / Z; v_ = 1 - yy / 192
im_ = blend_stack(np.interp(v_, [0, .16, .42, .62, .85, 1], [0, 1, 2, 3, 4, 5]), ('c21a4c', 'e82e58', 'ff5a6c', 'ff7c84', 'e23560', '8a1240')); im = Image.fromarray(np.uint8(im_.clip(0, 255))); d = ImageDraw.Draw(im)
rs = random.Random(2)
for i in range(96):
    x = i * 1024 / 96 + rs.uniform(-3, 3); a, b_ = rs.uniform(26, 60), rs.uniform(120, 166); line(bez((x, a), (x + rs.uniform(-5, 5), 100), (x + rs.uniform(-3, 3), b_)), mix('d22452', 'ff5a6c', rs.uniform(0, .5)), rs.uniform(1.2, 2.8))
soft(lambda q, k: [q.ellipse(((x - 46) * k, 62 * k, (x + 46) * k, 84 * k), fill=230) for x in (60, 190, 330, 455, 570, 700, 830, 965)], 'ffd0d4', 6, 150)
stamp('lips', .12, 0, 1.2)

# ---- down the throat: gums, then nothing but stars. u round, v from the lips (0) down (1)
canvas('throat', '0a0a2e'); yy, xx = np.mgrid[0:H, 0:W] / Z; v_ = 1 - yy / 320; sp = ((xx / 1024 * 7 + v_ * 1.3) % 1.0); st = np.clip((np.abs(sp - .5) * 2 - .62) / .3, 0, 1)
im_ = blend_stack(np.interp(v_, [0, .12, .30, .55, 1], [0, 1, 2, 3, 4]), ('8a1240', '6a0f4a', '3a1070', '141250', '070820')); im_ = im_ * (1 - .5 * st[..., None]) + np.array([60, 90, 220.]) * .5 * st[..., None]
im = Image.fromarray(np.uint8(im_.clip(0, 255))); d = ImageDraw.Draw(im); stars(260, 3, lambda x, y: y < 235, 16, (.8, 2.6)); stamp('throat', .3, 0, 1)
canvas('void', '05071a'); yy, xx = np.mgrid[0:H, 0:W] / Z; dx, dy = (xx - 192) / 188, (yy - 192) / 188; r_ = np.hypot(dx, dy); th = np.arctan2(dy, dx); w_ = np.abs(((th / tau * 4 + 1.5 * np.log(r_ + .06)) % 1.0) - .5) * 2
im_ = blend_stack(np.interp(r_, [0, .35, .7, 1], [0, 1, 2, 3]), ('fff6d8', '5a3ad8', '1a1a6a', '0a0c30')); k_ = np.clip((w_ - .7) / .3, 0, 1) * .6 * np.clip(r_ * 3, 0, 1); im_ = im_ * (1 - k_[..., None]) + np.array([120, 170, 255.]) * k_[..., None]
im = Image.fromarray(np.uint8(im_.clip(0, 255))); d = ImageDraw.Draw(im); stars(110, 6, big=9); stamp('void', .4, 0, 1)

# ---- eye: the teal iris of all our characters, a bit bloodshot, because it has been dark down there for a long time
canvas('eye', 'fffdf4', k=1.6)
rs = random.Random(9)
for i in range(16):
    t = tau * i / 16 + rs.uniform(-.1, .1); p = [(160 + r * cos(t + rs.uniform(-.07, .07)), 160 + r * sin(t + rs.uniform(-.07, .07))) for r in (158, 146, 134, 122, 112)]; line(p[:rs.randint(3, 5)], 'f2a0a4', 2.0)
r = 88
for k in range(40): t = 1 - k / 40; ell(160, 160, r * t, r * t, mix('075a62', '2fe6cc', (k / 40) ** .7))
for k in range(90): t = random.uniform(0, tau); a, b_ = r * .62, r * random.uniform(.75, .97); line([(160 + a * cos(t), 160 + a * sin(t)), (160 + b_ * cos(t), 160 + b_ * sin(t))], random.choice(['0a7f80', '7df5e2']), 1.6)
d.ellipse(((160 - r) * Z, (160 - r) * Z, (160 + r) * Z, (160 + r) * Z), outline=hx('052b38'), width=int(8 * Z)); ell(160, 160, r * .60, r * .60, '0a0a18'); ell(160 - r * .32, 160 - r * .36, r * .27, r * .27, 'ffffff'); ell(160 + r * .3, 160 + r * .34, r * .12, r * .12, 'c8f6ff')
stamp('eye', .08, 0, .6)

# ---- tongue. u across, v from the root (0) to the tip (1)
canvas('tongue', 'c8304e', 'ff8290')
soft(lambda q, k: q.rectangle((0, 0, 26 * k, 640 * k), fill=255), 'b8243f', 16, 150); soft(lambda q, k: q.rectangle((294 * k, 0, 320 * k, 640 * k), fill=255), 'b8243f', 16, 150)
soft(lambda q, k: q.line([(160 * k, 60 * k), (166 * k, 330 * k), (160 * k, 640 * k)], fill=255, width=int(16 * k)), 'a01c3c', 4, 210)
rs = random.Random(1)
for i in range(330):
    x, y = rs.uniform(20, 300), rs.uniform(20, 630)
    if abs(x - 162) < 15: continue
    e = rs.uniform(2.5, 5.2); px = im.getpixel((int(x * Z), int(y * Z))); ell(x, y + 1.5, e, e, mix(px, 'a01c3c', .30)); ell(x, y, e * .85, e * .8, mix(px, 'ffd0d4', .38))
stamp('tongue', .16, 0, 1.2)

# ---- eye stalks and lids
canvas('stalk', '4a2ab4', '9a66f4')
for i in range(9): y = 30 + i * 56; soft(lambda q, k: q.rectangle((0, y * k, 256 * k, (y + 17) * k), fill=255), '2e1688', 4, 150); line([(0, y + 24), (256, y + 24)], 'b690ff', 2.4)
stars(60, 2, big=5, size=(.8, 2.2)); stamp('stalk', .28, 0, 1.6)
canvas('lid', '6a3ed8', 'b080ff')
stars(46, 12, big=5, size=(.8, 2.4)); stamp('lid', .24, 0, 1.6)
save('Walkabout')
