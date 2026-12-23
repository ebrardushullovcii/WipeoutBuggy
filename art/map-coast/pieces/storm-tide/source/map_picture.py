"""The two maps in docs/storm-tide.md: the island at normal and at high water, with the lanes of the big waves. Reads storm-tide.json."""
import json
import math

from PIL import Image, ImageDraw, ImageFont

from tide import *

W, HT = 1600, 1000; K = W / 684; FONT = ART + '/screens/fonts/BowlbyOne-Regular.ttf'; INK = (16, 42, 60); at = lambda x, y: (W / 2 + x * K, HT / 2 - (y - 100) * K)
if not os.path.exists(ROOT + '/work/map-after.png'):
  for name, up in (('before', False), ('after', True)):
        bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend'); up and flood(); bpy.context.scene.camera = bpy.data.objects['plan']; render(ROOT + '/work/map-%s.png' % name, 100, 12, (W, HT))
J = json.load(open(ROOT + '/storm-tide.json')); ims = [Image.open(ROOT + '/work/map-%s.png' % n).convert('RGB') for n in ('before', 'after')]; d = ImageDraw.Draw(ims[1]); f = ImageFont.truetype(FONT, 26); big = ImageFont.truetype(FONT, 46)
for q in J['lanes']:
    a, b = at(*q['start']), at(*q['shore']); t = math.atan2(b[1] - a[1], b[0] - a[0]); n = (-math.sin(t), math.cos(t)); h = J['wave_width_m'] / 2 * K
    for s in (0, 1, 2, 3):              # the wave at four moments of its way
        p = [a[i] + (b[i] - a[i]) * s / 3 for i in (0, 1)]; pts = [(p[0] + n[0] * h * u + math.cos(t) * 9 * (1 - u * u), p[1] + n[1] * h * u + math.sin(t) * 9 * (1 - u * u)) for u in [k / 8 - 1 for k in range(17)]]; d.line(pts, INK, 15, 'curve'); d.line(pts, (255, 255, 255), 9, 'curve')
    p = [a[i] + (b[i] - a[i]) * .5 for i in (0, 1)]; d.ellipse([p[0] - 24, p[1] - 24, p[0] + 24, p[1] + 24], (255, 201, 58), INK, 5); d.text(p, '%d%s' % (q['road'], q['lane']), INK, f, 'mm')
for im, text in zip(ims, ('WAVES 1 TO 10', 'WAVE 11: 6 M HIGHER')):
    d = ImageDraw.Draw(im); w = d.textlength(text, big); d.rounded_rectangle([W - 74 - w, 28, W - 30, 108], 16, INK); d.text((W - 52 - w, 66), text, (255, 241, 216), big, 'lm')
out = Image.new('RGB', (W, 2 * HT + 16), (255, 255, 255)); out.paste(ims[0], (0, 0)); out.paste(ims[1], (0, HT + 16)); os.makedirs(REPO + '/docs/storm-tide', exist_ok=True); out.resize((W * 3 // 4, (2 * HT + 16) * 3 // 4), Image.LANCZOS).save(REPO + '/docs/storm-tide/before-and-after.jpg', quality=84)
