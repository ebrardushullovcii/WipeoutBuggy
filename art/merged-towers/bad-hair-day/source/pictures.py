"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-clumps': 'stuck-together', 'stage-zap': 'boom-on-the-coast', 'stage-coast': 'on-the-coast', 'studio-surfer': 'surfer',
            **{'studio-' + n: n for n in ('tower', 'back', 'boom', 'livewire', 'face', 'hair', 'gusto', 'gusto-front', 'chair', 'sign', 'sign-back', 'ground', 'knocked-out')}}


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
# same place, camera and light: the two finished towers on the left, Bad Hair Day on the right
both = Image.new('RGB', (2020, 625), 'white')
for k, n in enumerate(('stage-before', 'stage-coast')): both.paste(work(n).resize((1000, 625), Image.LANCZOS), (1020 * k, 0))
small(both, 'compare-with-gusto-and-livewire')
