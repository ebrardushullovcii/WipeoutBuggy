"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'final/abduction.png': 'abduction', 'final/abduction-from-above.png': 'abduction-from-above', 'mount-alien-abduction-close.png': 'on-the-buggy',
            **{'studio-%s.png' % n: n for n in ('mothership', 'mothership-back', 'mum', 'nozzle', 'mumphone', 'mumphone-call')}}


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
