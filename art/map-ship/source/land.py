"""The ship as one height field: sea floor, gangways, net, and a deck full of long waves. python source/land.py writes work/map.npz and work/map.json."""
from design import *
import json
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
import drivable
WORK = HERE / '..' / 'work'; WORK.mkdir(exist_ok=True)
Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float); XY = np.stack((X, Y), -1)
def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def box(x, y, w, l, turn=0.):
    """Metres to a rectangle, below zero inside."""
    a = radians(turn); p = np.abs((X - x) * cos(a) + (Y - y) * sin(a)) - w / 2; q = np.abs((Y - y) * cos(a) - (X - x) * sin(a)) - l / 2
    return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0)
def oval(x, y, a, b): return (np.hypot((X - x) / a, (Y - y) / b) - 1) * min(a, b)
def at(Z, x, y):
    a, b = np.broadcast_arrays(np.asarray(x, float), y); return map_coordinates(Z, [b.ravel() - Y0, a.ravel() - X0], order=1, mode='nearest').reshape(a.shape)
edge = outline(); inside = (np.abs(Y) < half_width(X)) & (X > STERN) & (X < BOW)
D = cKDTree(edge).query(XY, workers=4)[0] * np.where(inside, -1, 1)      # metres past the edge of the deck, below zero on board
def near(q): return cKDTree(q).query(XY, workers=4)[0]
road = np.minimum.reduce([near(q) for q in paths])
regions = [g.outside(X, Y) for g in groups] + [np.maximum(abs(X - x), abs(Y - y)) - 5 for r, x, y, t, n in sites if not n]
pad = np.minimum.reduce(regions) if regions else np.full(X.shape, 99.)

# ---- The deck
turn = BEND * np.sin(X / 95 + 1) * np.cos(Y / 80)
Z = DECK + WAVE * (1 - np.abs(np.sin(pi * (X * np.cos(turn) + Y * np.sin(turn)) / LONG)))
def level(d, z, w, k=1.): global Z; Z = Z + (z - Z) * ease(w, 0, d) * k
def bump(d, h, w): global Z; Z = Z + h * ease(w, 0, d)
level(-D - 9, DECK, 20)                                                  # the last metres before the edge are level
level(np.hypot(X, Y) - 24, DECK + .8, 26)                                # round the tank
for x, y, w, l, z in cake: level(box(x, y, w, l), z, 14)
x, y, a, b, h = pool; level(oval(x, y, a, b) - 4, DECK + .6, 16); bump(oval(x, y, a, b), -h, 7)
x, y, a, b, h = dry_pool; level(oval(x, y, a, b) - 13, DECK + .8, 14); bump(oval(x, y, a, b), -h, 14)
x, y, r, h = helipad; level(np.hypot(X - x, Y - y) - r - 17, DECK + .6, 12); bump(np.hypot(X - x, Y - y) - r, h, 16)
level(np.hypot(X - funnel[0], Y - funnel[1]) - 40, DECK, 18)             # firm level ground for the slide
# ---- Cabin Crescent: the stern deck, a bank up to the roofs, and chutes down between the cabins
h, w = stern_deck; R = np.hypot(X - CRES_X, Y); T = np.degrees(np.arctan2(Y, X - CRES_X))
level(np.maximum(np.maximum(abs(Y) - w, X + 236), -280 - X), h, 22, (D < -2) * 1.)
roof = np.interp(abs(T), [a for a, _ in crescent[:4]], [z for _, z in crescent[:4]]) - .1
ends = np.maximum(12.7 - abs(T), abs(T) - 57.) * radians(1) * CRES_R     # metres past both ends of the row; the middle stays open for the race
porch = np.minimum.reduce([np.abs(T - s * a) for s in (1, -1) for a in (crescent[1][0], crescent[3][0])]) * radians(1) * CRES_R        # every second cabin has a bank in front too, the others a drop
ridge = np.where(R < CRES_R - 6, roof - .36 * np.maximum(0, CRES_R - 6.5 - R), roof - np.where(porch < 6.5, .40 * np.maximum(0, R - CRES_R - 6.5), .40 * np.maximum(0, R - CRES_R + 5) - .2 * ease(12, 6.5, porch) * np.clip(R - CRES_R + 5, 0, 11.5))) - .5 * np.maximum(0, ends)
Z = np.where((D < 0) & (R > 40), np.maximum(Z, ridge), Z)
# ---- Things to jump off
x, y, w, h = high_dive; v = Y - y; side = np.maximum(0, abs(X - x) - w / 2)      # climbs from y - 24, ends in a lip, drops away steeply behind it
ramp = np.where(v < 0, h * np.clip((v + 24) / 24, 0, 1) ** 1.5, h - .6 * v) - .6 * side
Z = np.where(D < 0, np.maximum(Z, np.where(ramp > 0, DECK + .8 + ramp, -99)), Z)
for x, y, w, l, h in sundecks: level(box(x, y, w, l) - 9, float(np.median(Z[box(x, y, w, l) < 9])), 10); bump(box(x, y, w, l), h, 9.5)
# The foot of the water slide is ground, so you can get on it from outside too
fx, fy = funnel[:2]; r = np.hypot(X - fx, Y - fy); start = SLIDE_END - degrees(SLIDE_RISE / SLIDE_UP / SLIDE_R)
along = np.radians((np.degrees(np.arctan2(Y - fy, X - fx)) - start + 40) % 360 - 40) * SLIDE_R        # metres along the slide from its start
rise = np.where(along * SLIDE_UP < SLIDE_FOOT, along * SLIDE_UP, SLIDE_FOOT - .6 * (along - SLIDE_FOOT / SLIDE_UP))
foot = DECK + rise + .12 * np.clip(r - SLIDE_R, -SLIDE_W / 2, SLIDE_W / 2) - .6 * np.maximum(0, r - SLIDE_R - SLIDE_W / 2)
Z = np.where((r < 60) & (along > -30) & (along < 60), np.maximum(Z, foot), Z)
# ---- Roads: even from side to side and wide enough for a boss, and they roll gently with the waves
for q in paths:
    on = at(D, *q.T) < -6; q = q[on]; z = gaussian_filter1d(at(Z, *q.T), 22, mode='nearest'); d, k = cKDTree(q).query(XY, workers=4)
    m = ease(22, 9.5, d); Z = Z + (z[k] - Z) * m * (D < 0)
Z = Z + (DECK + .8 - Z) * ease(34, 20, np.hypot(X, Y))
# ---- Kickers and lifeboats need fair ground below them
fits = []
for i, (a, b) in enumerate(cones + boats):
    w = 14. if i < len(cones) else 17.; r = np.hypot(X - a, Y - b); m = r < w; q = np.linalg.lstsq(np.c_[X[m] - a, Y[m] - b, np.ones(m.sum())], Z[m], rcond=None)[0]; q[:2] *= min(1, .12 / max(1e-6, hypot(q[0], q[1])))
    Z = Z + ease(w + 5, w - 1, r) * ease(2, 9, pad) * ease(6, 12, road) * (q[0] * (X - a) + q[1] * (Y - b) + q[2] - Z); fits.append((a, b, float(q[2]), float(q[0]), float(q[1])))
level(np.hypot(X - catch[0], Y - catch[1]) - 9, float(at(Z, *catch)), 12)
level(np.hypot(X - bottle[0], Y - bottle[1]) - 11, float(at(Z, *bottle[:2])), 12)
# ---- Level ground for towers, beside a road as high as the road
Z = gaussian_filter(Z, .8); levels = []
allroads = np.vstack(paths); tree = cKDTree(allroads)
for q in [(g.x, g.y) for g in groups] + [(x, y) for r, x, y, t, n in sites if not n]:
    far, i = tree.query(q); z = float(at(Z, *q)); levels.append(z + float(ease(34, 20, far)) * (float(at(Z, *allroads[i])) - z))
for _ in range(4): levels = [min([h] + [k + .42 * float(e[o <= 0].min()) for o, k in zip(regions, levels) if o is not e]) for e, h in zip(regions, levels)]
for e, h in zip(regions, levels): Z = Z + ease(13, 1, e) * (h - Z)
for e, h in zip(regions, levels): Z[e <= 1.45] = h
# Levelling the nearby squares can pull the deck out from under a kicker.
# Support its tilted lip, then taper back into the wave before the next square.
for x, y, height, dx, dy in fits[:len(cones)]:
    r = np.hypot(X - x, Y - y)
    plane = height + dx * (X - x) + dy * (Y - y)
    apron = plane - .52 * np.maximum(0, r - 11.8)
    blend = ease(17., 16., r) * ease(1.45, 2.5, pad)
    Z += blend * np.maximum(0, apron - Z - .015)
deck = Z.copy()
# ---- The net: down from the edge, level, and up again to its lip. A lap round the ship is 1.7 km
prof = np.interp(D, [0, 1.5, 3, 7.5, 9.5, 11, 14, 15.5, 18, 21.5, 23, 25.5], [DECK, DECK - .35, DECK - 1.05, NET_LOW + 1., NET_LOW + .25, NET_LOW, NET_LOW, NET_LOW + .25, NET_LOW + 1.3, NET_LIP - 1.1, NET_LIP - .3, NET_LIP - .1])
Z = np.where(D < 0, Z, prof)
ship = D < NET                                                          # everything you can drive on
# ---- Gangways: through a gap in the net's lip, down into the sea and on for a bit below it
gang = np.zeros(X.shape, bool)
for x, s in gangways:
    v = abs(X - x); e = gang_edge(x); u = np.maximum(0, s * Y - e); z = DECK - GANG_FALL * np.where(u < 8, u * u / 16, u - 4) - GANG_FALL * 4 * ease(8, 30, u)
    apart = .56 * np.maximum(0, v - GANG_W / 2); cut = z + apart; Z = np.where((s * Y > e - 1) & (D < NET + 2), np.maximum(Z, z - apart), Z); Z = np.where((s * Y > e - 1) & (D < NET + 2), np.minimum(np.where(v < GANG_W / 2, z, Z), cut), Z)
    strip = (v < GANG_W / 2) & (s * Y > e) & (s * Y < gang_y(x, -3.)); gang |= strip; Z = np.where(strip, z, Z)
ship |= gang
# Past the rail the ground drops to the sea floor. The hull (parts.py) stands in front of that step, so no car ever meets it
side = cKDTree(np.argwhere(ship) + [Y0, X0]).query(np.stack((Y, X), -1), workers=4)
past = side[0]; cell = np.argwhere(ship)[side[1]]; edge_z = Z[cell[..., 0], cell[..., 1]]
# ---- All of it drivable: nothing too steep, no sharp feet. The rule for every map
pinned = pad <= 1.45; indoors = np.zeros(X.shape, bool); front = np.zeros(X.shape, bool)
for x, y, z, a in cabins: indoors |= box(x, y, 12, 12, a) < -.2; front |= (box(x, y, 12, 12, a) < 4) & ((R < CRES_R - 5) | ((porch < 6) & (R > CRES_R + 5)))
indoors |= np.hypot(X - fx, Y - fy) < funnel[2] - .5
keep = pinned | (road < 4) | (np.hypot(X, Y) < 20) | front | ((D > -1) & ~gang & (D < NET)) | gang | ((abs(along) < 25) & (along > 1) & (along * SLIDE_UP < SLIDE_FOOT) & (abs(np.hypot(X - fx, Y - fy) - SLIDE_R) < SLIDE_W / 2 - .5))
for x, y in cones: keep |= np.hypot(X - x, Y - y) < 12.6
for x, y in boats: keep |= box(x, y, 25, 14) < 0
keep |= ~ship; raw = Z.copy()
Z = np.where(ship | (past < 3), np.where(ship, Z, edge_z), Z); gx, gy = X[0], Y[:, 0]
Z, _ = drivable.make(Z, gx, gy, keep & ~indoors, indoors | (past > 2), steep=.62, deep=-99.); moved = np.where(ship, Z - raw, 0)
print('made drivable: %.0f m2 changed, up to %+.1f and %+.1f m' % ((abs(moved) > .05).sum(), moved.max(), moved.min()))
Z = np.where(ship, Z, np.where(past < 1.2, edge_z, FLOOR))
slope = np.hypot(*np.gradient(Z))

# ---- Gray paint, darker where a road runs. No lighter than 7e7e7e: up to there the import counts plain gray as firm ground, above it as grass
C = np.full((*Z.shape, 3), 0.); hue = lambda h: np.array(list(bytes.fromhex(h * 3))) / 255.
def dye(c, w=1.): global C; C = C + np.asarray(w, float)[..., None] * (hue(c) - C)
dye('72', np.ones(Z.shape)); dye('7e', ease(13, 16.5, Z)); dye('62', ease(12, 8, Z) * ship); dye('66', .8 * ease(.25, .5, slope))
dye('50', ease(9, 7.5, road)); dye('7e', .8 * np.exp(-((road - 8.2) / .6) ** 2)); dye('5c', ease(3, 0, pad)); dye('48', ease(3, 0, past) * ease(NET - 1.6, NET - .4, D) * ship)
dye('46', ~ship * 1.)

def xyz(q): q = np.asarray(q); return np.c_[q, at(Z, *q.T)]
def length(q): return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
def on(label, a, b, up=.82): return (label, a, b, float(at(Z, a, b)) + up)
loot = [on('Dry pool', -92, -62), on('Cake top', 126, 0), on('Helipad', 246, 0), ('First cabin', *cabins[0][:2], cabins[0][2] + .82), ('Last cabin', *cabins[3][:2], cabins[3][2] + .82), ('Starboard cabin', *cabins[7][:2], cabins[7][2] + .82),
        on('In the net to port', 20, 162.5), on('In the net to starboard', 60, -162.5), on('Bow', 294, 0), on('Sun deck', 250, 62), on('Stern', -292, 40), ('Slide landing', -112, 3, float(at(Z, -112, 3)) + .82)]
byroad = [cKDTree(q) for q in paths]; served = [(1 + int(np.argmin([t.query((x, y))[0] for t in byroad])), x, y, t_, n) for _, x, y, t_, n in sites]
line = outline(4.)
plan = dict(extent=(X0, X1, Y0, Y1), names=names, from_wave=FROM_WAVE, roads=[xyz(q).tolist() for q in paths], groups=[dict(name=g.name, x=g.x, y=g.y, deg=g.deg, corners=g.corners(), h=levels[i]) for i, g in enumerate(groups)],
            sites=served, cabins=cabins, cones=fits[:len(cones)], boats=fits[len(cones):], funnel=funnel, bottle=(*bottle, float(at(Z, *bottle[:2]))), catch=catch, flight_seconds=FLIGHT, loot=loot, lips=lips, resets=resets, gate=gate, race_exit=race_exit,
            pool=(*pool, float(at(Z, pool[0], pool[1])) + pool[4] - .15), slide=dict(start=start, base=DECK), edge=xyz(line).tolist(), ice=ICE, sea=SEA)
if __name__ == '__main__':
    for q, n in zip(plan['roads'], names):
        q = np.array(q); print('%-17s %.0f m long, %.0f m in a straight line, steepest over 4 m %.0f%%' % (n, length(q), hypot(*q[0, :2]), 100 * np.max(abs(q[8:, 2] - q[:-8, 2]) / np.linalg.norm(q[8:, :2] - q[:-8, :2], axis=1))))
    m = ship & (past == 0) & ~indoors; print('deck, net and gangways %.0f m2, heights %.1f to %.1f, steeper than 30 deg %.1f%%, steepest %.0f deg' % (m.sum(), Z[m].min(), Z[m].max(), 100 * (slope[m] > .577).mean(), degrees(atan(np.sort(slope[(D < NET - 2) & ~indoors])[-20]))))
    np.savez(WORK / 'map.npz', z=Z.astype('f'), rgb=C.astype('f'), ship=ship, d=D.astype('f')); (WORK / 'map.json').write_text(json.dumps(plan))
