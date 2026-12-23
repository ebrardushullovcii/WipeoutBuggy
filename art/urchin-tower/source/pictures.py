"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONE = ('tower back face oops send asleep knocked-out bell wave sign hats little-slide rope bunk frame tent school roof clock sharpener splinters big-sister-lap mohawk chart shoes iron headmistress throne '
       'small small-moves sister sister-moves beanbag far-away hop').split()
# name: (pictures, columns, width of one)
SHEETS = {'path-playtime': (['studio-playtime-%d' % k for k in range(1, 7)], 6, 400), 'path-sharp-lessons': (['studio-lessons-%d' % k for k in range(1, 7)], 6, 400),
          'moves': (['studio-' + n for n in ('send', 'send-2', 'oops', 'asleep', 'bell', 'wave', 'knocked-out', 'knocked-out-side')], 4, 560), 'both-paths': (['studio-mix-6-2', 'studio-mix-2-6'], 2, 860),
          'knocked-out-tiers': (['studio-mix-3-out', 'studio-mix-6-0-out', 'studio-mix-0-6-out'], 3, 640), 'distance': (['studio-tower', 'studio-tower_lod1', 'studio-tower_lod2', 'studio-mix-6-2', 'studio-mix-6-2_lod1', 'studio-mix-6-2_lod2'], 6, 400)}


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue())
    print(name, im.size, b.tell() // 1024, 'KB')


def work(name): return Image.open('%s/work/%s.png' % (HOME, name)).convert('RGB')


os.makedirs(HOME + '/renders', exist_ok=True)
for n in ONE: small(work('studio-' + n), n)
for n in ('coast', 'sixes', 'driver', 'belts'): small(work('stage-' + n), {'sixes': 'coast-tier-6', 'driver': 'from-behind-the-wheel', 'belts': 'on-the-bumper'}.get(n, n))
for name, (names, cols, w) in SHEETS.items():
    im = [work(n) for n in names]
    im = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in im]
    h = max(i.height for i in im)
    sheet = Image.new('RGB', ((w + 8) * cols - 8, (h + 8) * ((len(im) + cols - 1) // cols) - 8), 'white')
    for k, i in enumerate(im): sheet.paste(i, (k % cols * (w + 8), k // cols * (h + 8) + (h - i.height)))
    small(sheet, name)
