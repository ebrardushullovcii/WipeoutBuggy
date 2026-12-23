"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder for full-size copies]    Reads the finished pictures in work/ and writes renders/"""
import io
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
__file__ = HERE + '/towers.py'
exec(open(__file__, encoding='utf8').read())
CHARACTERS = {'cannon': 'Riptide', 'freezer': 'Brain Freeze', 'fan': 'Gusto', 'lightning': 'Livewire', 'decoy': 'Big Phony', 'ramp': 'Kicker', 'lighthouse': 'Glare', 'whirlpool': 'Gurgle', 'lifeguard': 'Whistler'}
PICTURES = {'stage-road': 'in-the-game', 'stage-above': 'in-the-game-from-above'} | {'studio-' + n: 'close-up-' + n for n in ('crown', 'back', 'top', 'surfer', 'jewel', 'wave', 'words', 'landing', 'lighter')}
PATHS = {(r['tower'], *r['show_tiers']): r['path'] for r in json.load(open(HOME + '/places.json'))['places']}
FULL = sys.argv[1] if len(sys.argv) > 1 else None


def save(im, name):
    small = im
    if im.width > 1920: small = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    for q in range(92, 40, -4):
        b = io.BytesIO(); small.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')
    if FULL: im.save(os.path.join(FULL, name + '.jpg'), quality=93)


def sheet(end, cell):
    """All 18 in one picture: six across, the two paths of a tower side by side."""
    bar = cell // 11
    font = ImageFont.truetype(ART + '/screens/fonts/BowlbyOne-Regular.ttf', bar // 2)
    im = Image.new('RGB', (6 * cell, 3 * (cell + bar)), (22, 42, 66))
    d = ImageDraw.Draw(im)
    for i, (key, (_, data, _, _)) in enumerate(TOWERS.items()):
        for k, (a, b) in enumerate(((6, 2), (2, 6))):
            x, y = (i % 3 * 2 + k) * cell, i // 3 * (cell + bar)
            im.paste(Image.open('%s/work/studio-%s-%d%d%s.png' % (HOME, key, a, b, end)).convert('RGB').resize((cell, cell), Image.LANCZOS), (x, y))
            d.text((x + cell / 2, y + cell + bar / 2), '%s: %s' % (CHARACTERS[key], PATHS[data, a, b]), font=font, fill=(255, 226, 150), anchor='mm')
    return im


os.makedirs(HOME + '/renders', exist_ok=True)
for path, name in PICTURES.items(): save(Image.open('%s/work/%s.png' % (HOME, path)).convert('RGB'), name)
save(sheet('', 640), 'all-18-heads')
save(sheet('-whole', 640), 'all-18-towers')
if FULL:
    for key in TOWERS:
        for t in ('62', '26'): Image.open('%s/work/studio-%s-%s.png' % (HOME, key, t)).convert('RGB').save('%s/%s-%s.jpg' % (FULL, key, t), quality=93)
