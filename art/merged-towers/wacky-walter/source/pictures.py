"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-dance': 'dance', 'stage-slap': 'slap-on-the-coast', 'stage-road': 'between-the-surfers', 'stage-next': 'next-to-the-speed-trap',
            **{'studio-' + n: n for n in ('tower', 'back', 'walter', 'jacket', 'gusto', 'big-phony', 'board', 'made-you-look', 'car', 'key', 'below', 'slap', 'throw', 'knocked-out', 'upside-down')}}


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
# same place, camera and light: the two finished towers on the left, Wacky Walter on the right
both = Image.new('RGB', (2020, 625), 'white')
for k, n in enumerate(('stage-before', 'stage-dance')): both.paste(work(n).resize((1000, 625), Image.LANCZOS), (1020 * k, 0))
small(both, 'compare-with-gusto-and-big-phony')
# what the crowd does
names = ('studio-surfer-look', 'studio-surfer-dance', 'studio-surfer-fold')
three = Image.new('RGB', (2120, 700), 'white')
for k, n in enumerate(names): three.paste(work(n).resize((700, 700), Image.LANCZOS), (710 * k, 0))
small(three, 'surfers')
# the lighter versions
three = Image.new('RGB', (2120, 583), 'white')
for k, n in enumerate(('studio-tower', 'studio-tower_lod1', 'studio-tower_lod2')): three.paste(work(n).resize((700, 583), Image.LANCZOS), (710 * k, 0))
small(three, 'lighter-versions')
