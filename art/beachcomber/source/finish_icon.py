"""Turns ../work/icon.png into ../icons/beachcomber.png: same trim, colour lift and navy and white edge as the other icons (../../weapons-and-items/source/finish_icons.py). Also puts it next to finished ones in ../work/icons.png."""
import os
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = os.path.dirname(ROOT); os.makedirs(ROOT + '/icons', exist_ok=True); t = open(ART + '/weapons-and-items/source/finish_icons.py', encoding='utf8').read(); exec(t[t.index('def grow'):t.index('for n in N:')])
im = Image.open(ROOT + '/work/icon.png').convert('RGBA'); ys, xs = np.where(np.asarray(im)[..., 3] > 40); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); w, h = im.size; k = (512 - 54) / max(w, h); p = im.convert('RGBa').resize((round(w * k), round(h * k)), Image.LANCZOS).convert('RGBA'); C = Image.new('RGBA', (512, 512)); C.paste(p, ((512 - p.size[0]) // 2, (512 - p.size[1]) // 2))
x = np.asarray(C).astype(float) / 255; al = x[..., 3]; rgb = x[..., :3]; g = rgb.mean(-1, keepdims=True); rgb = np.clip(g + (rgb - g) * 1.22, 0, 1); rgb = np.clip((rgb - .5) * 1.05 + .515, 0, 1); navy = np.array([11, 27, 48]) / 255; white = np.array([1, .99, .95]); A = grow(al, 17); N1 = grow(al, 11)[..., None]
res = rgb * al[..., None] + (navy * N1 + white * (1 - N1)) * (1 - al[..., None]); Image.fromarray(np.uint8(np.dstack([res, np.maximum(A, al)]).clip(0, 1) * 255), 'RGBA').save(ROOT + '/icons/beachcomber.png')
I = [ART + '/new-enemies/icons/%s.png' % n for n in ('surfer-leader', 'rubber-surfer')] + [ROOT + '/icons/beachcomber.png']; W = Image.new('RGB', (300 * len(I), 380), (24, 132, 126))
for i, f in enumerate(I):
    q = Image.open(f)
    for s, at in ((290, (300 * i + 5, 5)), (64, (300 * i + 118, 305))): a = q.resize((s, s), Image.LANCZOS); W.paste(a, at, a)
W.save(ROOT + '/work/icons.png')
