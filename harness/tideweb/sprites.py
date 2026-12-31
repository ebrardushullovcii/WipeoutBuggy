"""Makes the see-through pictures of the browser version out of what TideSprites.cpp took on two floors: python3 sprites.py <folder with sheets.txt> [more folders]. Needs numpy and Pillow.
Where a thing covers the floor, both pictures show the same. Where only its shadow lies, both floors are darker by the same share. So the two of them give the colour and how much of the floor comes through."""
import json, pathlib, sys
import numpy as np
from PIL import Image
here = pathlib.Path(__file__).parent; to = here / 'pics'; to.mkdir(exist_ok=True)
index = json.loads((to / 'index.json').read_text()) if (to / 'index.json').exists() else {}
load = lambda f: np.asarray(Image.open(f).convert('RGB')).astype(np.float32) / 255
SHARP = 1.25  # pixels of a picture for one of the game's units. The biggest ones get 1
def alone(cut):
    """Without the bits of the neighbours that reach over the edge."""
    S = 3; m = np.asarray(cut.getchannel('A')) > 24; h, w = (n // S + 1 for n in m.shape); m = np.pad(m, ((0, h * S - m.shape[0]), (0, w * S - m.shape[1]))).reshape(h, S, w, S).any((1, 3))
    left = {(int(y), int(x)) for y, x in np.argwhere(m)}; parts = []
    while left:
        todo = [left.pop()]; part = []
        while todo:
            y, x = todo.pop(); part.append((y, x))
            for n in ((y + a, x + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if n in left: left.remove(n); todo.append(n)
        parts.append(part)
    most = max(map(len, parts), default=0); edge = lambda y, x: x < 1 or y < 1 or x >= w - 2 or y >= h - 2; gone = np.zeros((h, w), bool)
    for part in parts:
        if len(part) < most * .15 and any(edge(*c) for c in part): gone[tuple(np.array(part).T)] = True
    if not gone.any(): return cut
    a = np.array(cut); a[np.repeat(np.repeat(gone, S, 0), S, 1)[:a.shape[0], :a.shape[1]]] = 0; return Image.fromarray(a, 'RGBA')
def soft(cut, wide=40):
    """A shadow that's longer than its place fades out and doesn't end in a straight line."""
    a = np.array(cut); rim = np.minimum(np.arange(a.shape[1])[None], np.arange(a.shape[0])[:, None]) / wide
    a[..., 3] = np.where(a[..., 3] < 190, a[..., 3] * np.clip(rim, 0, 1), a[..., 3]); return Image.fromarray(a, 'RGBA')
for folder in map(pathlib.Path, sys.argv[1:]):
    lines = (folder / 'sheets.txt').read_text(encoding='utf-8-sig').split('\n') if (folder / 'sheets.txt').exists() else []
    floors = next(([x / f'floor-{t}.png' for t in (0, 1)] for x in (folder, *map(pathlib.Path, sys.argv[1:])) if (x / 'floor-1.png').exists()), None) if lines else None
    for f in folder.glob('isle*-p*.png'): Image.open(f).convert('RGB').save(to / (f.stem + '.png'))
    if not lines: continue
    if not floors: print('no floors for', folder); continue
    B = [load(f) for f in floors]; D = B[0] - B[1]
    for line in filter(None, lines):
        name, frames, zoom, wide, high, low, *who = line.split(); frames = int(frames); zoom, wide, high, low = map(float, (zoom, wide, high, low))
        for f in range(frames):
            files = [folder / f'{name}-{f}-{t}.png' for t in (0, 1)]
            if not all(x.exists() for x in files): print('missing', files[0].name); continue
            P = [load(x) for x in files]
            T = np.clip(((P[0] - P[1]) * D).sum(2) / (D * D).sum(2), 0, 1); T = np.where(T > .985, 1, np.where(T < .02, 0, T))[..., None]
            C = np.clip(((P[0] - T * B[0]) + (P[1] - T * B[1])) / 2, 0, 1); A = 1 - T; C = np.where(A > .004, C / np.maximum(A, .004), 0)
            # The game's bright picture squeezes the light colours, so a shadow takes more light than colour away. It's as dark as it looks, and a bit blue.
            dark = np.clip(1 - ((P[0] + P[1]).sum(2) / (B[0] + B[1]).sum(2))[..., None], 0, 1); W = np.clip((T - .5) / .25, 0, 1); dark = np.where(dark > .03, dark, 0)
            C = C * (1 - W) + np.array([.02, .10, .16]) * W; A = A * (1 - W) + np.maximum(A, dark * 1.12) * W; A = np.where(A < .06, 0, A)  # what's left there is noise
            # The light floor makes the picture pale. On the island everything has this much more colour.
            grey = C.mean(2, keepdims=True); C = np.clip((grey + (C - grey) * 1.22 - .5) * 1.12 + .455, 0, 1)
            whole = Image.fromarray((np.clip(np.concatenate([C, A], 2), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
            for one in who:
                key, x, y = one.split(':'); x, y = float(x), float(y); x0, y0 = round(x - wide / 2), round(y - high * (1 - low))
                cut = alone(whole.crop((x0, y0, round(x0 + wide), round(y0 + high)))); cut = soft(cut); box = cut.getchannel('A').point(lambda a: 255 * (a > 24)).getbbox()
                if not box: print('nothing at', key, f); continue
                cut = cut.crop(box); k = (SHARP if wide < 300 * zoom else 1) / zoom; size = (max(1, round(cut.width * k)), max(1, round(cut.height * k)))
                # Premultiplied while it shrinks, or dark edges appear.
                a = np.asarray(cut).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; small = np.stack([np.asarray(Image.fromarray(a[..., i]).resize(size, Image.LANCZOS)) for i in range(4)], 2)
                small[..., :3] /= np.maximum(small[..., 3:], 1) / 255; key = f'{key}-{f}' if frames > 1 else key
                Image.fromarray(np.clip(small + .5, 0, 255).astype(np.uint8), 'RGBA').save(to / f'{key}.png')
                index[key] = [round((x0 + box[0] - x) / zoom, 2), round((y0 + box[1] - y) / zoom, 2), round(cut.width / zoom, 2), round(cut.height / zoom, 2)]
(to / 'index.json').write_text(json.dumps(index, separators=(',', ':'))); print(len(index), 'pictures')
