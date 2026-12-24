"""The finished colours of the ground: a honey-coloured wooden deck, a red running track where the surfers walk, tiles round the pools,
a cake with pink filling, and a rope net all the way round.
python source/paint.py, after land.py. Writes work/paint.npz.

The fourth channel says what the ground is made of. Game/Tools/shaders/deck_ground.hlsl draws the planks, tiles and ropes from it,
worked out from the place, so nothing here has to be redone when a road or a pool moves:
0 rope net, 1/3 plain enamel, 2/3 planks, 1 tiles."""
import json
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import design as d
from design import np, HERE
from math import *
WORK = HERE / '..' / 'work'
ROPE, ENAMEL, PLANKS, TILES = 0., 1 / 3, 2 / 3, 1.
honey, sun, shade, track, white, navy, teal, aqua, pink, sponge, icing = 'd9964f', 'efb873', 'b06c36', 'd9503a', 'fbf5e6', '1f3a5f', '0f8f9f', '3fd5d3', 'ff8fae', 'eeb765', 'fff4e0'

if __name__ == '__main__':
    m = np.load(WORK / 'map.npz'); Z = m['z'].astype(float); D = m['d'].astype(float); ship = m['ship']; plan = json.loads((WORK / 'map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']
    Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float); XY = np.stack((X, Y), -1)
    def noise(size, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=Z.shape), size, mode='wrap'); return n / n.std()
    def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    def near(q): return cKDTree(np.asarray(q)[:, :2]).query(XY, workers=4)[0]
    def box(x, y, w, l, turn=0.):
        a = radians(turn); p = np.abs((X - x) * cos(a) + (Y - y) * sin(a)) - w / 2; q = np.abs((Y - y) * cos(a) - (X - x) * sin(a)) - l / 2; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0)
    def oval(x, y, a, b): return (np.hypot((X - x) / a, (Y - y) / b) - 1) * min(a, b)
    C = np.zeros((*Z.shape, 3)); K = np.full(Z.shape, PLANKS); hue = lambda h: np.array(list(bytes.fromhex(h))) / 255
    def dye(c, w=1., kind=None):
        w = np.clip(np.broadcast_to(np.asarray(w, float), Z.shape), 0, 1); C[:] += w[..., None] * (hue(c) - C)
        if kind is not None: K[w > .5] = kind
    A, B, F = noise(22, 1), noise(7, 2), noise(1.6, 3); road = near(np.vstack(plan['roads'])); hollow = gaussian_filter(Z, 11) - Z; slope = np.hypot(*np.gradient(gaussian_filter(Z, 1.)))
    # ---- The deck: bleached on the crests, darker in the troughs, so the waves read from far away
    dye(honey); dye(sun, .6 * ease(.1, 1.7, -hollow)); dye(shade, .5 * ease(.1, 1.8, hollow))
    # Boards of 4 metres on top, each a little lighter or darker: the planks themselves are too thin to be seen from far away
    row = np.floor(Y / 5.); dice = lambda i, j: np.random.default_rng(9).random((512, 512))[i.astype(int) % 512, j.astype(int) % 512]; board = np.floor((X + 90 * dice(row, row * 0)) / 34.); tone = dice(row + 7, board + 40)
    dye('9a5626', .4 * (tone < .36)); dye('ffd796', .4 * (tone > .66)); dye('7a431f', .45 * (np.abs((X + 90 * dice(row, row * 0)) / 34. % 1 - .5) > .5 - .5 / 34))
    # ---- The sleeping deck of the crescent and the bank up to it
    h, w = d.stern_deck; R = np.hypot(X - d.CRES_X, Y); dye('b06f3e', .55 * ease(15., 17., Z) * (X < -214) * (D < -3))
    # ---- Cake: white icing on top of every step, sponge and pink cream on its sides
    x, y, big = d.cake[0][:3]; on = box(x, y, big + 26, big + 26); cake = ease(3, -1, on) * (road > 9)
    body = cake * ease(13.9, 14.6, Z); dye(sponge, body, ENAMEL)
    for (_, _, _, _, top), low in zip(d.cake, (d.DECK, d.cake[0][4], d.cake[1][4])): half = (low + top) / 2 + .1; dye(pink, body * ease(.95, .55, abs(Z - half)))
    for x, y, w, l, top in d.cake: dye(icing, body * ease(1.6, .3, box(x, y, w, l)) * ease(.95, .5, abs(Z - top)))
    # ---- Pools. Tiles all round, a deep blue bottom
    for (x, y, a, b, h), bottom in ((d.pool, aqua), (d.dry_pool, '9fe3e6')):
        o = oval(x, y, a, b); free = ease(7.5, 9, road); rim = np.hypot((X - x) / (a + 6), (Y - y) / (b + 6)) - 1; dye(white, ease(.004, -.012, rim) * free, TILES); dye(bottom, ease(.6, -.6, o), TILES); dye(teal, .9 * ease(.9, .5, abs(o - .3)), TILES)
    # ---- Helipad and sun decks
    x, y, r, h = d.helipad; q = np.hypot(X - x, Y - y); dye(navy, ease(r + 1.2, r + .2, q), ENAMEL); dye('ffc52e', ease(1.1, .5, abs(q - r - 1.6)), ENAMEL)
    for x, y, w, l, h in d.sundecks: o = box(x, y, w, l); dye(sun, ease(8.5, 7.5, o)); dye('f7dfb2', ease(1.2, .2, o))
    # ---- Round the tank: white, with a blue ring
    q = np.hypot(X, Y); dye('f0e2c4', ease(25.8, 25., q))
    # ---- The running track. The surfers use it, although there's a sign
    dye('8f5d36', .5 * ease(11.5, 8.6, road) * (q > 24)); dye(track, ease(8.6, 7.8, road) * (q > 24), ENAMEL); dye('e8664b', .6 * ease(.3, 1.4, B + .4 * A) * ease(8.6, 7.8, road) * (q > 24))
    # ---- Tower room: darker boards with a pale rim
    pads = np.minimum.reduce([g.outside(X, Y) for g in d.groups] + [np.maximum(abs(X - x), abs(Y - y)) - 5 for r, x, y, t, n in plan['sites'] if not n])
    dye('8a5733', .75 * ease(3.6, .4, pads), PLANKS)
    # ---- The edge of the deck, the net and its lip
    dye(white, ease(-5.2, -4.4, D) * (D < 0), ENAMEL); dye(navy, ease(.5, .2, abs(D + 5.6)), ENAMEL)
    net = (D >= 0) * (D < d.NET + 3); dye('fff0cf', net * 1., ROPE); dye('fff8ea', net * ease(d.NET - 1.8, d.NET - 1., D), ENAMEL)
    gang = np.zeros(Z.shape, bool)
    for x, s in d.gangways: v = abs(X - x); e = d.gang_edge(x); g = (v < d.GANG_W / 2 + .6) * (s * Y > e - .5) * ship; gang |= g > 0; dye('5d7f95', g * 1., ENAMEL); dye(track, g * ease(8.5, 7.9, v), ENAMEL)
    # ---- What isn't ship: the bottom of the sea
    dye('0b5d8c', ~ship * 1., ENAMEL); dye('2aa7b5', ~ship * .5 * ease(.2, 1.2, A)); dye('0b5d8c', gang * ease(1., -2., Z) * .5)
    C *= (1 + .02 * F)[..., None]; np.savez(WORK / 'paint.npz', rgb=np.clip(C, 0, 1).astype('f'), kind=K.astype('f'))
    from PIL import Image
    s = np.array([-.35, -.45, .82]); G = np.gradient(Z); N = np.stack([-G[1], -G[0], np.ones_like(Z)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray((np.clip(C * (.4 + .75 * np.clip(N @ s, 0, 1))[..., None], 0, 1)[::-1] * 255).astype('u1')).save(WORK / 'paint.png')
