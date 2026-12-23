"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-stuck': 'on-the-coast', 'stage-lick': 'licking', 'stage-bag': 'bag',
            **{'studio-' + n: n for n in ('tower', 'back', 'phony', 'brrr', 'ticklish', 'wig', 'cone', 'cone-back', 'penguin', 'sign', 'sign-after', 'bag-ready', 'bag-throw', 'prices', 'lost-tongues', 'below', 'knocked-out',
                                          'surfer-face', 'pieces')}}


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
# same place, camera and light: the two finished towers on the left, Free Samples on the right
both = Image.new('RGB', (2020, 625), 'white')
for k, n in enumerate(('stage-before', 'stage-after')): both.paste(work(n).resize((1000, 625), Image.LANCZOS), (1020 * k, 0))
small(both, 'compare-with-big-phony-and-brain-freeze')
# what the crowd does
names = ('studio-surfer-lick', 'studio-surfer-stuck', 'studio-surfer-push')
three = Image.new('RGB', (2120, 700), 'white')
for k, n in enumerate(names): three.paste(work(n).resize((700, 700), Image.LANCZOS), (710 * k, 0))
small(three, 'surfers')
