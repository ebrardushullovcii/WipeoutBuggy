"""Small JPGs for the repo, each under 400 KB, and large ones to look at: python pictures.py [folder for the large ones]"""
import io
import os
import sys

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'camera': 'from-the-ride', 'above': 'from-above', 'funnel': 'the-ferry-goes-down', 'ride': 'behind-the-car', 'draining': 'the-lake-runs-out', **{'studio-' + n: 'close-up-' + n for n in ('whirlpool', 'wave', 'ferry', 'propeller', 'captain', 'piano', 'pianist', 'boots')}}
os.makedirs(HOME + '/renders', exist_ok=True)
for source, name in PICTURES.items():
    path = '%s/work/%s.png' % (HOME, source)
    if not os.path.exists(path): print('missing', source); continue
    im = Image.open(path).convert('RGB')
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')
    if len(sys.argv) > 1: os.makedirs(sys.argv[1], exist_ok=True); im.save('%s/%s.jpg' % (sys.argv[1], name), quality=95)
