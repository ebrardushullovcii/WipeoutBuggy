"""Draws a scene of the tower defense as the board does, and says how much of every rider can be seen.

  play scene <island> <level> <wave> <seconds> <seed> | python3 harness/tide/draw.py out.png [--zoom 1.0] [--art art/screens/img]

Needs Pillow and numpy. It is for judging islands and crowds without Unreal. The board itself draws a little more.
"""
import argparse
import sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw

SS = 2


def main():
    a = argparse.ArgumentParser()
    a.add_argument('out')
    a.add_argument('--zoom', type=float, default=1, help='size of riders, 1 is today')
    a.add_argument('--art', default='art/screens/img')
    a.add_argument('--quiet', action='store_true', help='no picture, only the numbers')
    o = a.parse_args()
    roads, pools, land, towers, riders, look, name = [], [], [], [], [], None, ''
    for line in sys.stdin:
        kind, *f = line.split()
        if kind == 'road':
            v = list(map(float, f)); roads.append(list(zip(v[::2], v[1::2])))
        elif kind == 'pool': pools.append(list(map(float, f)))
        elif kind == 'land': land.append(list(map(float, f)))
        elif kind == 'tower': towers.append((float(f[0]), float(f[1]), f[2], int(f[3]), int(f[4]), f[5]))
        elif kind == 'rider': riders.append((float(f[0]), float(f[1]), f[2], float(f[3]), float(f[4])))
        elif kind == 'look': look = list(map(int, f))
        elif kind == 'name': name = ' '.join(f)

    @lru_cache(None)
    def art(path, w, h):
        i = Image.open(f'{o.art}/{path}.png').convert('RGBA')
        i = i.crop(i.getbbox())
        k = min(w / i.width, h / i.height)
        return i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.LANCZOS)

    def rgb(n): return (n >> 16 & 255, n >> 8 & 255, n & 255)
    sea, shore, sand, lawn, dirt = map(rgb, look[:5])
    im = Image.new('RGB', (1920 * SS, 1080 * SS), sea)
    d = ImageDraw.Draw(im)
    def circle(x, y, r, c, **k): d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=c, **k)
    for grow, c in ((31, shore), (13, (255, 255, 255)), (6, sand), (-22, lawn)):
        for ax, ay, bx, by, r in land:
            circle(ax, ay, r + grow, c); circle(bx, by, r + grow, c)
            d.line([ax * SS, ay * SS, bx * SS, by * SS], fill=c, width=round(2 * (r + grow) * SS))
        if not land: d.rounded_rectangle([(79 - grow) * SS, (118 - grow) * SS, (1402 + grow) * SS, (970 + grow) * SS], (132 + grow) * SS, fill=c)
    for x, y, r in pools:
        circle(x, y, r + 14, sand)
    for x, y, r in pools:
        circle(x, y, r, shore)
    for x, y, r in pools:
        circle(x, y, r - 9, sea)
    for w, c in ((106, tuple(int(v * .75) for v in dirt)), (96, sand), (74, dirt)):
        for r in roads:
            d.line([(x * SS, y * SS) for x, y in r], fill=c, width=w * SS, joint='curve')
    im = im.resize((1920, 1080), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    def put(i, x, y): im.paste(i, (round(x), round(y)), i)
    tank = art('props/tank-3', 166, 164)
    ex, ey = roads[0][-1]
    d.ellipse([ex - 69, ey - 69, ex + 69, ey + 69], fill=(20, 120, 130), outline=(20, 25, 45), width=7)
    put(tank, ex - tank.width / 2, ey + 42 - tank.height)
    for x, y, kind, ta, tb, merge in sorted(towers, key=lambda t: t[1]):
        d.ellipse([x - 39, y - 39, x + 39, y + 39], fill=(181, 123, 71), outline=(20, 25, 45), width=5)
        size = 127 if merge != '-' else 112
        stem = f'icons/tower-{merge}' if merge != '-' else f'towers/{kind}-0' if ta + tb == 0 else f'towers/{kind}-{"a" if ta >= tb else "b"}{max(ta, tb)}'
        i = art(stem, size, size)
        put(i, x - i.width / 2, y + 8 - i.height)
    owner = np.zeros((1080, 1920), np.int32)
    area = []
    for n, (x, y, kind, health, wide) in enumerate(riders, 1):
        s = wide * o.zoom
        i = art(f'icons/enemy-{kind}', round(s), round(s))
        left, top = round(x - i.width / 2), round(y + s * .39 - i.height - (24 if kind == 'flyer' else 0))
        put(i, left, top)
        mask = np.asarray(i)[:, :, 3] > 128
        area.append(mask.sum())
        t, l = max(0, top), max(0, left)
        m = mask[t - top:, l - left:]
        m = m[:max(0, 1080 - t), :max(0, 1920 - l)]
        owner[t:t + m.shape[0], l:l + m.shape[1]][m] = n
        if health < 1:
            d.rectangle([x - s * .44, top - 11, x + s * .44, top - 3], fill=(20, 25, 45))
            d.rectangle([x - s * .44 + 1, top - 10, x - s * .44 + 1 + (s * .88 - 2) * max(0, health), top - 4], fill=(90, 200, 80))
    seen = np.bincount(owner.ravel(), minlength=len(riders) + 1)[1:] / np.maximum(1, area) if riders else np.array([1.])
    print(f'{name}: {len(riders)} riders, {len(towers)} towers. Seen on average {seen.mean():.0%}, less than half seen {(seen < .5).sum()}, hardly seen {(seen < .25).sum()}')
    if not o.quiet: im.save(o.out)


main()
