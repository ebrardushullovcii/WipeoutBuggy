"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-zap': 'zap', 'stage-light': 'on-the-coast', 'stage-road': 'from-the-road', 'stage-bag': 'bag', 'studio-zap': 'zap-close',
            **{'studio-' + n: n for n in ('tower', 'back', 'lamp', 'moth', 'longing', 'zapped', 'finger', 'livewire', 'swatter', 'lost-and-fried', 'chart', 'thank-you', 'moth-sign', 'bag-waits', 'bag-flies', 'knocked-out', 'below')}}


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
# same place, camera and light: the two finished towers on the left, the Bug Zapper on the right
both = Image.new('RGB', (2020, 625), 'white')
for k, n in enumerate(('stage-before', 'stage-zap')): both.paste(work(n).resize((1000, 625), Image.LANCZOS), (1020 * k, 0))
small(both, 'compare-with-livewire-and-big-phony')
# what the crowd does
names = ('studio-surfer-walk', 'studio-surfer-fly', 'studio-surfer-zap', 'studio-surfer-lie')
four = Image.new('RGB', (2830, 700), 'white')
for k, n in enumerate(names): four.paste(work(n).resize((700, 700), Image.LANCZOS), (710 * k, 0))
small(four, 'surfers')
# the versions for far away, all at the same size
if all(os.path.exists('%s/work/studio-tower%s.png' % (HOME, l)) for l in ('_lod1', '_lod2')):
    three = Image.new('RGB', (2420, 571), 'white')
    for k, n in enumerate(('studio-tower', 'studio-tower_lod1', 'studio-tower_lod2')): three.paste(work(n).resize((800, 571), Image.LANCZOS), (810 * k, 0))
    small(three, 'distance')
