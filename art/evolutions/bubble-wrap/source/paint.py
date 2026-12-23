# Paints the maps of Bubble Wrap: stickers, tape and the soap film. Needs Pillow and NumPy: python paint.py
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index('# ---- flat paint swatches')]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'").replace('N=4096', 'N=2048'))
random.seed(4)
P0, O0 = (Image.open(ART + '/more-weapons/source/maps/Weapons2_%s.png' % n).convert('RGB') for n in ('Paint', 'ORM'))
for n in SW: x, y, w, h = R[n]; box = (x, y, x + w, y + h); atlas.paste(P0.crop(box), (x, y)); orm.paste(O0.crop(box), (x, y))
def frame(c='f8413a'):
    d.rectangle((0, 0, W, H), fill=hx('fff4d8')); d.rounded_rectangle((10 * Z, 10 * Z, W - 10 * Z, H - 10 * Z), 26 * Z, outline=hx(c), width=int(18 * Z))
# the sticker of the small bubbles, one size up, for the front
canvas('sticker', 'fff4d8'); frame(); txt(256, 92, 50, 'THIS WAY UP', '0b1b30'); line([(60, 134), (452, 134)], '0b1b30', 9); line([(60, 392), (452, 392)], '0b1b30', 9); txt(256, 436, 44, 'DRIVER INSIDE', '0b1b30')
for s in (-1, 1): x = 256 + s * 92; poly([(x, 158), (x + 70, 252), (x + 30, 252), (x + 30, 366), (x - 30, 366), (x - 30, 252), (x - 70, 252)], 'f8413a')
stamp('sticker', .4, 0, 3)
# and for whoever comes from behind
canvas('nopop', 'fff4d8'); frame(); txt(320, 108, 74, 'PLEASE', '0b1b30'); txt(320, 214, 92, 'DO NOT', 'f8413a', 0); txt(320, 334, 138, 'POP', 'f8413a', 0); line([(60, 420), (580, 420)], '0b1b30', 9); txt(320, 452, 34, 'YES, YOU TOO, KEVIN', '0b1b30'); stamp('nopop', .4, 0, 3)
canvas('tape', 'f8413a')
for i in range(3):
    x = i * 512; d.rectangle((x * Z, 0, (x + 512) * Z, 14 * Z), fill=hx('fff4d8')); d.rectangle((x * Z, 178 * Z, (x + 512) * Z, 192 * Z), fill=hx('fff4d8')); txt(x + 218, 92, 84, 'FRAGILE', 'fff4d8'); poly(starpts(x + 462, 98, 34), 'ffc21c')
stamp('tape', .25, 0, 3); canvas('tapeback', 'd9c398', 'f2e4bf'); stamp('tapeback', .4, 0, 3)
atlas.save(D_ + '/maps/BubbleWrap_Paint.png'); orm.quantize(256).convert('RGB').save(D_ + '/maps/BubbleWrap_ORM.png')

# ---- the film: u once round, v from the ground up. Soap colours in slow, marbled bands with thin bright edges, and clear skin between them
w, h = 1024, 512; v, u = np.mgrid[0:h, 0:w]; u = (u + .5) / w * tau; v = 1 - (v + .5) / h
warp = lambda a, b, p: np.sin(a * u + b * v * 6 + p)
s = v * 5.2 + .34 * warp(2, 1.1, .4) + .22 * warp(3, -1.7, 2.1) + .13 * warp(5, 2.6, 1.2) + .08 * warp(9, -3.1, .3); t = s + .25 * warp(1, .6, 3.) + .12 * warp(4, 3.3, 5)
hues = [hx(c) for c in ('ff7ac0', 'ffc46a', 'f6ff8e', '6ff2c4', '63c8ff', 'b58cff', 'ff7ac0')]; k = (t * .62) % 1 * 6
rgb_ = np.stack([np.interp(k, range(7), [c[i] for c in hues]) for i in range(3)], -1)
band = (.5 + .5 * np.sin(s * tau * .95)) ** 2.2; edge = np.clip(1 - np.abs(((s * .95 - .02) % 1) - .5) / .035, 0, 1) * .8
rgb_ = rgb_ * (1 - .55 * edge[..., None]) + 255 * .55 * edge[..., None]; lo = np.clip((.30 - v) / .30, 0, 1)
a = .03 + .19 * band + .13 * edge + .10 * lo ** 1.5
a *= 1 - .55 * np.clip((np.cos(u) - .55) / .3, 0, 1)          # clearer at the back, where the chase camera looks through
sheet = Image.new('RGBA', (1024, 768)); sheet.paste(Image.fromarray(np.dstack([rgb_, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA'), (0, 0))
# one small bubble of the wrap, seen from above: clear in the middle, soap colours towards a bright rim
v, u = np.mgrid[0:256, 0:256]; u, v = (u - 127.5) / 128, (127.5 - v) / 128; r = np.hypot(u, v); k = ((np.arctan2(v, u) / tau + .5) * 2 + r * .8) % 1 * 6
c = np.stack([np.interp(k, range(7), [c[i] for c in hues]) for i in range(3)], -1); m = np.clip((r - .74) / .16, 0, 1)[..., None]; c = c * (1 - m * .8) + 255 * m * .8
sheet.paste(Image.fromarray(np.dstack([c, 255 * (.02 + .14 * np.clip((r - .40) / .45, 0, 1) ** 2 + .22 * m[..., 0])]).clip(0, 255).astype(np.uint8), 'RGBA'), (0, 512)); sheet.save(D_ + '/maps/BubbleWrap_Film.png')
