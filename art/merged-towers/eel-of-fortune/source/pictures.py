"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'stage-spin': 'on-the-coast', 'stage-shock': 'shock-on-the-coast', 'stage-road': 'shock-from-the-road',
            **{'studio-' + n: n for n in ('tower', 'back', 'eel', 'eel-dizzy', 'eel-shocked', 'wheel', 'almost', 'livewire', 'livewire-pulls', 'riptide', 'riptide-sash', 'sign', 'prize', 'ground', 'shock', 'knocked-out')}}


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    with open('%s/renders/%s.jpg' % (HOME, name), 'wb') as f: f.write(b.getvalue())
    print(name, im.size, b.tell() // 1024, 'KB', q)


def work(name):
    return Image.open('%s/work/%s.png' % (HOME, name)).convert('RGB')


os.makedirs(HOME + '/renders', exist_ok=True)
for source, name in PICTURES.items(): small(work(source), name)
# same place, camera and light: the two finished towers, a finished merged tower, and this one. Only the part with the towers
three = Image.new('RGB', (2120, 1000), 'white')
for k, n in enumerate(('stage-before', 'stage-finished', 'stage-spin')): three.paste(work(n).crop((350, 0, 1050, 1000)), (710 * k, 0))
small(three, 'compare')
