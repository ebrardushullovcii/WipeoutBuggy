"""make_minimaps.py: draws the small round map of every level but the coast, from its walking grid and its roads, on the coast's wooden plate.
Use: python make_minimaps.py <repo> <minimap-base.png> <out folder> [Map ...]. Prints which part of the world each one shows. Redwater and the dam have those numbers in RoundScreens.cpp, for every other map the game does the same sum itself.
A map whose rows aren't in data yet is read from art/map-<name>/data."""
import csv, gzip, os, struct, sys, zlib
import numpy as np
repo, base, out = sys.argv[1:4]
LOOKS = {  # plate, land, hills, the lowest ground, roads that are still closed. void: what lies beyond the land, for a map with an end that you can see. end: the land also ends where it drops this low, in metres
    'Redwater': dict(plate='#A8482A', land='#DE9552', hills='#EDB473', low='#C97A3F', road='#F8DFA6'),
    'Dam': dict(plate='#3E7C86', land='#5F9C55', hills='#79B361', low='#D3BC86', road='#8A6B45'),
    'Ship': dict(plate='#2C6A84', land='#D9B988', hills='#EBD2A8', low='#C4A06D', road='#7C6650', void='#4E9DB8'),
    'Corn': dict(plate='#8C5F2B', land='#DDBB4C', hills='#EBCF72', low='#A9B253', road='#8A6B45'),
    'Airport': dict(plate='#55636F', land='#9CB689', hills='#B5CAA1', low='#86A277', road='#5C6470'),
    'Ski': dict(plate='#3E7AA3', land='#E3EDF5', hills='#FFFFFF', low='#BDD5E7', road='#7F9BB2'),
    'Moon': dict(plate='#3A3766', land='#FBD15C', hills='#FFE894', low='#EFB03A', road='#A9561A', void='#1E2040', end=-8),
}
CREAM, INNER = '#FBF0D0', (72, 732, 72, 612)  # what lies inside the plate's cream line, in pixels of the file
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def read_png(p):
    b = open(p, 'rb').read(); i, d = 8, b''
    while i < len(b):
        n, k = struct.unpack('>I4s', b[i:i + 8])
        if k == b'IHDR': w, h, depth, kind = struct.unpack('>IIBB', b[i + 8:i + 18]); assert (depth, kind) == (8, 6), (depth, kind)
        if k == b'IDAT': d += b[i + 8:i + 8 + n]
        i += n + 12
    raw = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w * 4 + 1); im = np.zeros((h, w * 4), np.uint8); last = np.zeros(w * 4, np.int32)
    for y in range(h):
        f, r = raw[y, 0], raw[y, 1:].astype(np.int32)
        if f == 1: r = r.reshape(-1, 4).cumsum(0).reshape(-1) & 255
        elif f == 2: r = (r + last) & 255
        elif f in (3, 4):
            r = r.copy()
            for x in range(w * 4):
                a = r[x - 4] if x > 3 else 0; c = last[x - 4] if x > 3 else 0; u = last[x]
                if f == 3: r[x] = (r[x] + (a + u) // 2) & 255
                else: q = a + u - c; pa, pu, pc = abs(q - a), abs(q - u), abs(q - c); r[x] = (r[x] + (a if pa <= pu and pa <= pc else u if pu <= pc else c)) & 255
        im[y] = r; last = r
    return im.reshape(h, w, 4)

def write_png(p, im):
    h, w = im.shape[:2]; raw = np.zeros((h, w * 4 + 1), np.uint8); raw[:, 1:] = im.reshape(h, -1)
    chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    open(p, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw.tobytes(), 9)) + chunk(b'IEND', b''))

def blur(a, r):
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2).astype(np.float32); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * r, 'edge'), k, 'valid'), ax, a)
    return a

def outside(m):  # everything that connects to the frame without crossing the land
    o = np.zeros_like(m); o[0] = o[-1] = True; o[:, 0] = o[:, -1] = True; o &= ~m
    while True:
        n = o.copy(); n[1:] |= o[:-1]; n[:-1] |= o[1:]; n[:, 1:] |= o[:, :-1]; n[:, :-1] |= o[:, 1:]; n &= ~m
        if (n == o).all(): return o
        o = n

plate = read_png(base).astype(np.float32); H, W = plate.shape[:2]; print('plate', W, H)
x0, x1, y0, y1 = INNER; blue = plate[78:98, 200:600, :3].mean((0, 1)); R = 14  # how round the plate's inner corners are
for name, look in LOOKS.items():
    if sys.argv[4:] and name not in sys.argv[4:]: continue
    data = next((d for d in (f'{repo}/data', f'{repo}/art/map-{name.lower()}/data') if os.path.exists(f'{d}/ground-{name.lower()}.bin.gz')), None)
    if not data: print(name, 'has no walking grid here, so it gets no picture'); continue
    read = lambda table: [r for r in csv.DictReader(open(f'{data}/{table}.csv', encoding='utf-8')) if r['Map'] == name]
    roads, spots = {name: {}}, {name: [(float(r['X']), float(r['Y'])) for r in read('map_sites')]}
    for r in read('map_road_points'): roads[name].setdefault(int(r['Road']), []).append((float(r['X']), float(r['Y'])))
    b = gzip.open(f'{data}/ground-{name.lower()}.bin.gz').read(); assert b[:4] == b'WBGR'
    _, w, h, cell, gx, gy, stages = struct.unpack('<7i', b[4:32]); gx, gy = gx / 100, gy / 100
    z = np.frombuffer(b, '<i2', w * h, 32).reshape(h, w) / 100.; shut = np.frombuffer(b, np.uint8, w * h, 32 + 2 * w * h).reshape(h, w)
    waters = [struct.unpack('<ii', b[32 + 3 * w * h + i * (8 + 2 * w * h):][:8]) for i in range(stages)]
    pad = 24; m = np.pad(shut == 0, pad)
    step = 4; small = m[:m.shape[0] // step * step, :m.shape[1] // step * step].reshape(m.shape[0] // step, step, -1, step).mean((1, 3)) > .3
    land = blur((~outside(small)).astype(np.float32), 3) > .5
    # The part that matters: every road and every place for a tower, with 22 m around them.
    A = np.array([q for l in roads[name].values() for q in l] + spots[name]); lo_, hi_ = A.min(0) - 22, A.max(0) + 22; ext = (lo_[0], hi_[0], lo_[1], hi_[1])
    scale = min((x1 - x0) / 2 / (ext[1] - ext[0]), (y1 - y0) / 2 / (ext[3] - ext[2])); mid = ((ext[0] + ext[1]) / 2, (ext[2] + ext[3]) / 2)
    print(name, 'grid', w, h, 'from', gx, gy, 'water stages', [(a, c / 100) for a, c in waters], 'height', z[shut == 0].min().round(1), z[shut == 0].max().round(1), 'land', [round(v) for v in ext])
    print(f'  C++: {{ "{name}", {{ TEXT("minimap-{name.lower()}"), {{ {mid[0]:.1f}f, {mid[1]:.1f}f }}, {scale:.4f}f }} }}')
    # every pixel of the file, two by two, asks the grid
    S = 2; px, py = np.meshgrid((np.arange(W * S) + .5) / S, (np.arange(H * S) + .5) / S)
    wx, wy = ((px - 52) / 2 - 175) / scale + mid[0], mid[1] - ((py - 52) / 2 - 145.5) / scale
    soft = blur((~outside(small)).astype(np.float32), 3); zs = np.pad(np.where(shut == 0, z, np.nan), pad, constant_values=np.nan)
    zs = zs[:small.shape[0] * step, :small.shape[1] * step].reshape(small.shape[0], step, -1, step); fill = np.nanmedian(z[shut == 0]); hs = blur(np.where(np.isnan(zs), fill, zs).mean((1, 3)).astype(np.float32), 3)
    def ask(a):
        u, v = (wx - gx + pad) / step - .5, (wy - gy + pad) / step - .5; i, j = np.clip(u.astype(int), 0, a.shape[1] - 2), np.clip(v.astype(int), 0, a.shape[0] - 2); fu, fv = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1)
        return (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv
    s, zz = ask(soft), ask(hs); on = s > .5
    lo, hi = np.percentile(hs[land], (24, 68)); full = max((c / 100 for _, c in waters), default=-99)
    im = np.zeros((H * S, W * S, 3), np.float32); tint = rgb(look['plate']); on[:] = True
    im[on] = rgb(look['land']); im[on & (zz > hi)] = rgb(look['hills']); im[on & (zz < (min(lo, full) if full > -99 and name == 'Dam' else lo))] = rgb(look['low'])
    if 'void' in look: im[(s <= .5) | (zz < look.get('end', -1e9))] = rgb(look['void'])
    for pts in roads[name].values():
        P = (np.array(pts) - mid) * scale * [1, -1]; P = (P + [175, 145.5]) * 2 + 52; near = np.full(px.shape, 1e9, np.float32)
        for a, c in zip(P[:-1], P[1:]):
            lo_, hi_ = np.minimum(a, c) - 9, np.maximum(a, c) + 9; sl = np.s_[max(int(lo_[1] * S), 0):int(hi_[1] * S) + 1, max(int(lo_[0] * S), 0):int(hi_[0] * S) + 1]
            v = c - a; t = np.clip(((px[sl] - a[0]) * v[0] + (py[sl] - a[1]) * v[1]) / max(v @ v, 1e-6), 0, 1); near[sl] = np.minimum(near[sl], np.hypot(px[sl] - a[0] - t * v[0], py[sl] - a[1] - t * v[1]))
        im[near < 6.6] = im[near < 6.6] * .2 + rgb(look['road']) * .8
    # The land fills the plate up to its cream line, with the same round corners.
    qx, qy = np.maximum(np.maximum(x0 + R - px, px - (x1 - R)), 0), np.maximum(np.maximum(y0 + R - py, py - (y1 - R)), 0)
    cover = ((np.hypot(qx, qy) <= R) & (px > x0) & (px < x1) & (py > y0) & (py < y1)).reshape(H, S, W, S).mean((1, 3))[..., None]
    # The wood between the cream line and the dark frame gets the map's own colour. Pixels on an edge get their share of it.
    ring = np.zeros((H, W), bool); ring[50:634, 50:754] = True; ring[y0 + R:y1 - R, x0:x1] = False; ring[y0:y1, x0 + R:x1 - R] = False
    share = np.clip((plate[..., 2] - plate[..., 0]) / (blue[2] - blue[0]), 0, 1)[..., None] * ring[..., None]
    def save(canvas, path):
        o = plate.copy(); o[..., :3] = np.clip(plate[..., :3] + share * (tint - blue), 0, 255)
        o[..., :3] = o[..., :3] * (1 - cover) + canvas.reshape(H, S, W, S, 3).mean((1, 3)) * cover
        write_png(path, np.clip(o + .5, 0, 255).astype(np.uint8))
    save(im, f'{out}/minimap-{name.lower()}.png')
    if name == 'Dam' and full > -99:
        lake = im.copy(); lake[on & (zz < full)] = blue
        save(lake, f'{out}/minimap-dam-lake.png')
