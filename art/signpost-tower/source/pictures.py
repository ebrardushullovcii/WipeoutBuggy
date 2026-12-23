"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-glare': 'coast', 'stage-last': 'last-tiers', 'stage-bus': 'bus-coast', 'stage-seat': 'seat',
            **{'studio-' + n: n for n in ('tower', 'back', 'face', 'map', 'explain', 'point', 'arrows', 'iron', 'scenic', 'scenic-late', 'rush', 'rush-late', 'roundabout', 'coach-parties', 'spaghetti', 'spaghetti-close', 'rush-hour', 'station', 'clock', 'shelter',
                                          'request-stop', 'telescope', 'knocked-out', 'knocked-out-big', 'fall', 'bus', 'bus-driver', 'bus-double', 'pieces')}}


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue())
    print(name, im.size, b.tell() // 1024, 'KB')


def work(name): return Image.open('%s/work/%s.png' % (HOME, name)).convert('RGB')


os.makedirs(HOME + '/renders', exist_ok=True)
for source, name in PICTURES.items(): small(work(source), name)
# the versions for far away, all at the same size
rows = [('studio-tower', 'studio-tower_lod1', 'studio-tower_lod2'), ('studio-coach-parties', 'studio-coach-parties_lod1', 'studio-coach-parties_lod2')]
sheet = Image.new('RGB', (3 * 610 - 10, sum(int(600 / work(r[0]).width * work(r[0]).height) + 10 for r in rows) - 10), 'white'); y = 0
for r in rows:
    h = int(600 / work(r[0]).width * work(r[0]).height)
    for k, n in enumerate(r): sheet.paste(work(n).resize((600, h), Image.LANCZOS), (610 * k, y))
    y += h + 10
small(sheet, 'distance')
