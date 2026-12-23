"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'coast-shake': 'on-the-coast', 'coast-wind': 'wind-on-the-coast', 'coast-throw': 'throw-on-the-coast', 'coast-pour': 'pour-on-the-coast', 'coast-road': 'from-the-road',
            **{'studio-' + n: n for n in ('tower', 'back', 'penguin', 'awake', 'gusto', 'beach', 'signs', 'shop', 'key', 'hat', 'shake', 'throw', 'pour', 'wipe', 'knocked-out', 'surfer-globe', 'distance')}}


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
# same place, camera and light: the two finished towers on the left, the Snow Globe on the right
both = Image.new('RGB', (2020, 625), 'white')
for k, n in enumerate(('coast-before', 'coast-shake')): both.paste(work(n).resize((1000, 625), Image.LANCZOS), (1020 * k, 0))
small(both, 'compare-with-penguin-and-gusto')
# the whole attack
strip = Image.new('RGB', (2020, 460), 'white')
for k, n in enumerate(('deep-breath', 'wind', 'throw')): strip.paste(work('studio-' + n).resize((667, 460), Image.LANCZOS), (676 * k, 0))
small(strip, 'attack')
