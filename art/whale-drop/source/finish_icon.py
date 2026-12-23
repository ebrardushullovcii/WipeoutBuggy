"""Trims, outlines and saves the icon with the same steps as weapons-and-items/source/finish_icons.py. python finish_icon.py raw.png"""
import os, sys, numpy as np; from PIL import Image, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(R + '/icons', exist_ok=True)
src = open(os.path.dirname(R) + '/weapons-and-items/source/finish_icons.py', encoding='utf8').read(); exec(src[src.index('def grow'):src.index('for n in N:')])
im = Image.open(sys.argv[1]).convert('RGBA'); a = np.asarray(im)[..., 3]; ys, xs = np.where(a > 40); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); w, h = im.size; k = (512 - 54) / max(w, h)
p = im.convert('RGBa').resize((round(w * k), round(h * k)), Image.LANCZOS).convert('RGBA'); C = Image.new('RGBA', (512, 512)); C.paste(p, ((512 - p.size[0]) // 2, (512 - p.size[1]) // 2)); x = np.asarray(C).astype(float) / 255; al = x[..., 3]; rgb = x[..., :3]
g = rgb.mean(-1, keepdims=True); rgb = np.clip(g + (rgb - g) * 1.22, 0, 1); rgb = np.clip((rgb - .5) * 1.05 + .515, 0, 1); navy = np.array([11, 27, 48]) / 255; white = np.array([1, .99, .95]); A = grow(al, 17); N1 = grow(al, 11)[..., None]
res = rgb * al[..., None] + (navy * N1 + white * (1 - N1)) * (1 - al[..., None]); out = Image.fromarray(np.uint8(np.dstack([res, np.maximum(A, al)]).clip(0, 1) * 255), 'RGBA'); out.save(R + '/icons/whale-drop.png')
W = Image.new('RGB', (900, 330), '#173a52'); O = os.path.dirname(R) + '/weapons-and-items/icons/'      # next to its approved neighbours, large and at 64 px
for i, f in enumerate((O + 'shark-pack.png', R + '/icons/whale-drop.png', O + 'rubber-duck-army.png')): q = Image.open(f).resize((240, 240), Image.LANCZOS); W.paste((24, 132, 126), (10 + 300 * i, 8, 280 + 300 * i, 252)); W.paste(q, (25 + 300 * i, 10), q); q = q.resize((64, 64), Image.LANCZOS); W.paste(q, (110 + 300 * i, 260), q)
W.save(R + '/work/icon_row.png')
