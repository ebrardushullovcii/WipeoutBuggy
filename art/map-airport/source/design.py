"""Lost Luggage International in plain shapes: where everything stands. Metres, +X east, +Y north, the tank in the middle.
land.py shapes the ground from this, shapes.py the solid pieces, build.py the Blender file."""
import sys
from math import *
from pathlib import Path
import numpy as np
import numba                                               # before map-coast's folder, which has a coverage.py that numba would trip over
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parents[1] / 'map-coast/source'))
from layout import Group                                   # the coast's groups of tower squares, 18 m apart

X0, X1, Y0, Y1 = -340, 340, -290, 290                      # the whole ground
TANK = 10.                                                 # height of the plaza
OVAL = (305, 255)                                          # inside this you play. A bank runs round it


def curve(points, step=.5):
    """A smooth line through the points, one point every half metre."""
    p = np.array(points, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    return CubicSpline(s, p, bc_type='natural')(np.linspace(0, s[-1], ceil(s[-1] / step) + 1))


# ---- Four baggage halls, and a road from each
names = ['Hall A', 'Hall B', 'Hall C', 'Hall D']
roads = [
    [(-236, 128), (-196, 124), (-164, 92), (-160, 50), (-116, 30), (-60, 34), (-13, 9)],
    [(238, 104), (196, 112), (154, 92), (138, 50), (94, 36), (52, 22), (13, 9)],
    [(-206, -186), (-178, -154), (-168, -104), (-122, -66), (-76, -66), (-36, -36), (-13, -9)],
    [(150, -222), (136, -178), (146, -124), (112, -78), (66, -70), (36, -36), (13, -9)]]
paths = [curve(p) for p in roads]
HALL = (26., 22.)                                          # length and width inside, open at both ends


def ahead(q, d):
    """Where the road is after d metres, and which way it goes there."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = min(int(np.searchsorted(s, d)), len(q) - 5); a, b = q[k], q[k + 4]; return (*a, degrees(atan2(b[1] - a[1], b[0] - a[0])))


halls = [(q[0][0] - 9 * cos(radians(t)), q[0][1] - 9 * sin(radians(t)), t) for q in paths for t in [ahead(q, 0)[2]]]

# ---- The trick: belts lie flat in the ground and carry whoever stands on them. road, from, to (metres along it), side of the button and how far along the belt it lies
WIDE, SPEED = 14., 5.                                      # width, metres per second towards the tank
belts = [('Arrivals A', 0, 4, 126, 1, .55), ('Arrivals B', 1, 4, 122, -1, .55), ('Arrivals C', 2, 4, 118, 1, .93), ('Arrivals D', 3, 4, 126, -1, .93), ('Transfer A', 0, 172, 246, 1, .5), ('Transfer B', 1, 160, 232, -1, .5)]
HUMPS, HUMP = (.86, .86, .74, .92, .5, .5), (3.4, 16.)       # one jump on every belt: how far along it, how high, and how long each side is
BUTTON, BESIDE = 3.4, 15.                                  # radius of the red button, and how far it lies from the middle of its belt

# ---- The runway, through the whole south. y, half its width, height, humps, how long and high each is
runway = dict(y=-132., half=22., z=6., humps=(-218, -130, 40, 98, 178, 238), long=20., h=4.)
flight9 = (-46., -132., 180., 60., 62., 7.)                # where the surfers' plane stops: x, y, where its nose points, length, span, height
QUEUE = 60.

# ---- Big jumps. All of them are ground, with slopes on every side: x, y, direction, length, width, height
piers = [(-54, 168, 84, 88, 24, 6.8), (0, 174, 90, 88, 24, 6.8), (54, 168, 96, 88, 24, 6.8)]      # the terminal: three long roofs you jump between
cases = [(-200, 176, 16, 24, 20, 4.6), (-160, 188, 16, 24, 20, 5.2), (-120, 200, 16, 24, 20, 5.8), (126, 200, -16, 24, 20, 5.8), (166, 188, -16, 24, 20, 5.2)]       # giant suitcases, lying flat
SLOPE, RIM = .47, 4.                                       # how steep their sides are, and the last metres of a roof, which turn up a little
planes = [(104, -16, 150), (-206, 8, 200), (-96, -206, 75), (12, -208, 102)]        # parked, and sunk in up to the windows: x, y, where the nose points
PLANE = (44., 46., 4.6)                                    # length, span, height
stairs = (228, -10, 90, 10.)                               # boarding stairs without a plane, the big ramp: lip x, y, heading, height
kickers = [(-52, 62), (32, -96), (-76, 4), (-112, -4), (196, 58), (-112, 104), (-252, 60), (-240, -76), (-246, -178), (200, -84), (212, -180), (60, -200), (-150, 0), (108, 112), (190, 146)]

# ---- Few things stand in the way
tower = (88, 92)                                           # control tower with the suitcase
board = (-6, 92, 90)                                       # departure board, you drive through underneath
engine, catch, FLIGHT = (-250, -132), (139, -3), 7.         # the launcher's pad, where it drops you, seconds in the air
LANE = (154, 34, 7.)                                       # level ground behind the landing, up to the bank at the edge: metres long, metres wide, height. You come in at 200 km/h, and any rise there throws you off the map
race_out, race_in = (-284, -44, 180), (288, 30, 180)

# ---- Where towers fit best. Same groups, numbers and kinds as on the other maps
groups = [
    Group('Tank pair', 'pair', -46, -6, 90, (0, 0)),
    Group('Carousel pair', 'pair', -190, 72, 90, (1, 1)),
    Group('Customs three', 'trio', -112, 60, 90, (1, 1, 1)),
    Group('Board four', 'quad', 34, 74, 45, (2, 1, 1, 2)),
    Group('Passport pair', 'pair', 170, 48, 100, (2, 2)),
    Group('Cargo pair', 'pair', -198, -84, 90, (3, 3)),
    Group('Window pair', 'pair', -110, -36, 10, (3, 3)),
    Group('Duty-free three', 'trio', 0, -72, 90, (4, 3, 3)),
    Group('Gate pair', 'pair', 150, -76, 60, (4, 4)),
    Group('Hangar pair', 'pair', 104, -198, 100, (4, 4))]
pads = [[(44, -10), (-26, 42), (32, 38)], [(-222, 102)], [(182, 78), (112, 66), (80, 60)], [(-146, -178), (-64, -38)], [(74, -44), (176, -200)]]


def numbered():
    """The same order as on Redwater, so every square keeps its number and kind."""
    out = []
    for r in range(5):
        alone = [(r, a, b, 0., 0) for a, b in pads[r]]
        linked = [(r, a, b, t, i) for i, g in enumerate(groups, 1) for (a, b, t), q in zip(g.squares(), g.routes) if q == r]
        shared = [q for q in linked if len(set(groups[q[4] - 1].routes)) > 1]
        own = [q for q in linked if q not in shared]
        out += alone + own + shared if r % 2 else shared + own + alone
    return out


sites = numbered()
resets = [(0, -44, 90), (0, 38, 90), (-42, 0, 180), (42, 0, 0), (-196, 124, 0), (-162, 60, -90), (-116, 30, 0), (100, 36, 180), (154, 92, -120), (196, 112, 180), (-178, -154, 60), (-168, -104, 60), (-122, -66, 0),
          (66, -70, 180), (142, -132, 90), (136, -178, 90), (-60, -132, 0), (68, -132, 0), (208, -132, 180), (-174, -132, 0), (-28, 236, 0), (90, 226, 200), (240, 60, 180), (262, -40, 180), (-270, 100, -30), (-150, -220, 20), (60, -232, 40), (210, -200, 120), (160, 4, 200), (-150, -30, 60)]


# ---- Shapes that both the ground and the pieces use
def local(X, Y, x, y, deg):
    """Metres along a direction and to the left of it, from a point."""
    c, s = cos(radians(deg)), sin(radians(deg)); return (X - x) * c + (Y - y) * s, (Y - y) * c - (X - x) * s


def roof(u, v, l, w, h):
    """A flat roof with a raised edge and a slope on every side. Height over the ground it stands on."""
    a, b = np.abs(u) - l / 2, np.abs(v) - w / 2; out = np.hypot(np.maximum(a, 0), np.maximum(b, 0)); edge = np.maximum(0, RIM + np.minimum(np.maximum(a, b), 0)); return h + np.where(out > 0, .34 * RIM - SLOPE * out, .34 * edge * edge / RIM * 1.)


def plane(u, v, l, span, h):
    """A plane sunk into the ground: a round back and two swept wings that end on the ground. The nose points along u."""
    body = h - .45 * np.hypot(np.maximum(0, np.abs(u) - l / 2 + h / .45 - 2), v); a = np.abs(v) / (span / 2); wing = (.72 * h) * (1.04 - a) - .4 * np.maximum(0, np.abs(u - .06 * l + .34 * np.abs(v)) - .09 * l); return np.maximum(body, wing)


def on_belt(x, y, slack=0.):
    """Which way the ground moves at each place: x and y, metres per second, and the number of the belt or -1."""
    P = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)), -1); out = np.zeros(P.shape); who = np.full(P.shape[:-1], -1)
    for i in range(len(belts)):
        q = strip(i); d, k = cKDTree(q).query(P); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; m = (d < WIDE / 2 + slack) & (k > 0) & (k < len(q) - 1); out[m] = t[k[m]] * SPEED; who[m] = i
    return out[..., 0], out[..., 1], who


def strip(i):
    """The middle of belt i, a point every half metre."""
    _, r, a, b, *_ = belts[i]; q = paths[r]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; return q[(s >= a) & (s <= b)]


def button(i):
    q = strip(i); k = int(belts[i][5] * len(q)); t = q[k + 1] - q[k]; t /= np.linalg.norm(t); return q[k] + np.array([-t[1], t[0]]) * BESIDE * belts[i][4]


def hump(i):
    q = strip(i); k = int(HUMPS[i] * len(q)); a, b = q[k - 4], q[k + 4]; return (*q[k], degrees(atan2(b[1] - a[1], b[0] - a[0])))


buttons = [tuple(button(i)) for i in range(len(belts))]
