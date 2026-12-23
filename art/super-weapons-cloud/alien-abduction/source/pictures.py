"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'final/abduction.png': 'abduction', 'final/abduction-from-above.png': 'abduction-from-above', 'mount-alien-abduction-close.png': 'on-the-buggy',
            **{'studio-%s.png' % n: n for n in ('mothership', 'mothership-back', 'mum', 'nozzle', 'mumphone', 'mumphone-call')}}
PICTURES = {k: v for k, v in PICTURES.items() if os.path.exists('%s/work/%s' % (HOME, k))}      # only what has been rendered again


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')


os.makedirs(HOME + '/renders', exist_ok=True)
for path, name in PICTURES.items():
    small(Image.open('%s/work/%s' % (HOME, path)).convert('RGB'), name)
# the same camera and light: Sharknado on the left, this one on the right
a = Image.open(HOME + '/../../super-weapons/renders/sharknado.png').convert('RGB'); b = Image.open(HOME + '/work/compare/abduction.png').convert('RGB')
both = Image.new('RGB', (2020, 625), 'white'); both.paste(a.resize((1000, 625), Image.LANCZOS), (0, 0)); both.paste(b.resize((1000, 625), Image.LANCZOS), (1020, 0)); small(both, 'compare-with-sharknado')
# caught surfers in the first version and now. work/before/ holds the pictures made with FROM=<folder of the old .blend files>
if os.path.exists(HOME + '/work/before/studio-caught.png'):
    a, b = (Image.open(HOME + '/work/' + n).convert('RGB').resize((1000, 769), Image.LANCZOS) for n in ('before/studio-caught.png', 'studio-caught.png'))
    both = Image.new('RGB', (2020, 769), 'white'); both.paste(a, (0, 0)); both.paste(b, (1020, 0)); small(both, 'caught-before-after')
