"""Writes the seamless water texture and the sheet of sea. Usage: python make_water.py <ArtCache>

water.png: red and green are the slope of small waves, blue is a web of foam bubbles, alpha is the light web on the sea floor.
sea.glb: a disc of water that follows the camera, fine near the middle and coarse far out.
Needs only NumPy, so it runs in Blender's Python or any other.
"""
import json, math, os, struct, sys, zlib
import numpy as np

out, N = os.path.abspath(sys.argv[-1]), 512
rng = np.random.default_rng(11)


def png(path, a):
    h, w, c = a.shape
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def waves():
    """Random waves between 2 and 15 per tile, made in frequency space, so the texture repeats without a seam."""
    k = np.fft.fftfreq(N, 1 / N); m = np.hypot(*np.meshgrid(k, k))
    f = np.where((m >= 2) & (m <= 15), np.maximum(m, 1) ** -1.7, 0) * np.exp(2j * np.pi * rng.random((N, N)))
    h = np.fft.ifft2(f).real
    return h / h.std()


def cells(per_side, warp):
    """Second nearest point minus the nearest: thin lines between round cells, like foam and light under water. One point per grid square."""
    p = rng.uniform(.14, .86, (per_side, per_side, 2))
    y, x = np.mgrid[0:N, 0:N] * per_side / N
    x, y = x + warp[0] * per_side / N, y + warp[1] * per_side / N
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    d1, d2 = np.full((N, N), 9.), np.full((N, N), 9.)
    for oy in range(-2, 3):
        for ox in range(-2, 3):
            q = p[(iy + oy) % per_side, (ix + ox) % per_side]
            d = np.hypot(ix + ox + q[..., 0] - x, iy + oy + q[..., 1] - y)
            d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d2 - d1


h = waves()
dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, -1, 0) - np.roll(h, 1, 0))
s = max(abs(dx).max(), abs(dy).max())
foam = np.zeros((N, N))
for count, size, amount in ((8, 8, .62), (17, 4, .38)):
    c = cells(count, (waves() * size, waves() * size))
    foam += amount * np.clip(1 - c * 2.1, 0, 1) ** 1.3
light = np.clip(1 - cells(6, (waves() * 12, waves() * 12)) * 1.25, 0, 1) ** 3.2
px = np.stack([.5 + dx / s / 2, .5 + dy / s / 2, foam / foam.max(), light / light.max()], 2)
os.makedirs(out, exist_ok=True)
png(os.path.join(out, 'water.png'), (np.clip(px, 0, 1) * 255 + .5).astype(np.uint8))


# ---- the disc
AROUND, r, rings = 224, .0, [.6]
while rings[-1] < 2600: rings.append(rings[-1] + max(.62, rings[-1] * .034))
ang = np.arange(AROUND) * 2 * np.pi / AROUND
v = [np.zeros((1, 3))] + [np.stack([np.cos(ang) * q, np.zeros(AROUND), np.sin(ang) * q], 1) for q in rings]
v = np.concatenate(v).astype(np.float32)
i = np.arange(AROUND); j = (i + 1) % AROUND
f = [np.stack([0 * i, 1 + j, 1 + i], 1)]
for k in range(len(rings) - 1):
    a, b = 1 + k * AROUND, 1 + (k + 1) * AROUND
    f += [np.stack([a + i, a + j, b + i], 1), np.stack([a + j, b + j, b + i], 1)]
f = np.concatenate(f).astype(np.uint32)
n = np.tile(np.array([0, 1, 0], np.float32), (len(v), 1))
assert np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])[1] > 0 and np.cross(v[f[-1, 1]] - v[f[-1, 0]], v[f[-1, 2]] - v[f[-1, 0]])[1] > 0
blob = f.tobytes() + v.tobytes() + n.tobytes()
views = [(0, f.nbytes, 34963), (f.nbytes, v.nbytes, 34962), (f.nbytes + v.nbytes, n.nbytes, 34962)]
g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='Sea')], materials=[dict(name='Sea')],
         meshes=[dict(name='Sea', primitives=[dict(attributes=dict(POSITION=1, NORMAL=2), indices=0, material=0)])],
         accessors=[dict(bufferView=0, componentType=5125, count=f.size, type='SCALAR'),
                    dict(bufferView=1, componentType=5126, count=len(v), type='VEC3', min=v.min(0).tolist(), max=v.max(0).tolist()),
                    dict(bufferView=2, componentType=5126, count=len(v), type='VEC3')],
         bufferViews=[dict(buffer=0, byteOffset=o, byteLength=l, target=t) for o, l, t in views], buffers=[dict(byteLength=len(blob))])
j = json.dumps(g).encode(); j += b' ' * (-len(j) % 4)
os.makedirs(os.path.join(out, 'water'), exist_ok=True)
open(os.path.join(out, 'water', 'Sea.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
print('WATER', len(rings), 'rings', len(f), 'triangles')
