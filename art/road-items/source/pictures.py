"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder for full-size copies]    Reads the finished pictures in work/ and writes renders/"""
import io
import os
import shutil
import sys
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {n: n for n in ('throw', 'landing', 'phony-hands', 'phony-gloves', 'phony-grip', 'handbag-flight', 'tug', 'fight', 'fight-from-above', 'shout', 'burst')} | {'studio-' + n: n for n in (
    'handbag', 'handbag-burst', 'handbag-small', 'purse', 'teeth', 'grandpa', 'grandpa-back', 'grandpa-face', 'grandpa-wake', 'grandpa-shout', 'grandpa-shout-face', 'grandpa-stomp')}

os.makedirs(HOME + '/renders', exist_ok=True)
for path, name in PICTURES.items():
    path = '%s/work/%s.png' % (HOME, path)
    if not os.path.exists(path): print(name, 'has no new picture'); continue
    im = Image.open(path).convert('RGB')
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')
    if len(sys.argv) > 1: shutil.copyfile(path, os.path.join(sys.argv[1], name + '.png'))
