"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-sweep': 'sweep', 'stage-wash': 'drive-through', 'stage-seat': 'driver-seat',
            **{'studio-' + n: n for n in ('tower', 'back', 'riptide', 'gusto', 'tub', 'hand', 'brushes', 'ground', 'bottle', 'washing', 'pump', 'knocked-out', 'asleep', 'sweeper', 'sweeper-back')}}


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue())
    print(name, im.size, b.tell() // 1024, 'KB')


def work(name):
    return Image.open('%s/work/%s.png' % (HOME, name)).convert('RGB')


os.makedirs(HOME + '/renders', exist_ok=True)
for source, name in PICTURES.items(): small(work(source), name)
# same place, camera and light: the two finished towers on the left, Car Wash on the right
both = Image.new('RGB', (2020, 625), 'white')
for k, n in enumerate(('stage-before', 'stage-wash')): both.paste(work(n).resize((1000, 625), Image.LANCZOS), (1020 * k, 0))
small(both, 'compare-with-riptide-and-gusto')
# what the crowd does
two = Image.new('RGB', (1410, 700), 'white')
for k, n in enumerate(('studio-surfer', 'studio-surfer-side')): two.paste(work(n).resize((700, 700), Image.LANCZOS), (710 * k, 0))
small(two, 'surfer')
# the three versions
three = Image.new('RGB', (2100, 540), 'white')
for k, n in enumerate(('studio-tower', 'studio-tower_lod1', 'studio-tower_lod2')): three.paste(work(n).resize((700, 538), Image.LANCZOS), (700 * k, 0))
small(three, 'distance')
