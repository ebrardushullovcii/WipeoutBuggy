"""Moon Beach in plain shapes: where everything stands. Metres, +X east, +Y north, the tank in the middle.
The map is a face: two eyes, two eyebrows, a grin, and the tank on the tip of the nose.
land.py shapes the ground from this, shapes.py the solid pieces, build.py the Blender file."""
import sys
from math import *
from pathlib import Path
import numpy as np
import numba                                               # before map-coast's folder, which has a coverage.py that numba would trip over
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent
sys.path[1:1] = [str(HERE / 'car')]; sys.path.append(str(HERE.parents[1] / 'map-coast/source'))
from layout import Group                                   # the coast's groups of tower squares, 18 m apart

X0, X1, Y0, Y1 = -340, 340, -290, 290                      # the whole ground
OVAL = (290, 245)                                          # inside this you play
TANK = 24.                                                 # height of the tip of the nose

# ---- The trick. On the ground everything weighs what it always does. These count only while no wheel touches the ground
GRAVITY = .4                                               # share of normal gravity in the air
FLIP_AIR = 4.                                              # seconds in the air before holding the gas starts a flip. 1.5 on the other maps, where the same jump is over 2.5 times as fast
CLOUD = (294, 249, 18., 7.)                                # the dust cloud: the oval where it stands, and how fast it throws cars back in and up, in m/s
ACROSS = 6.                                                # or without throwing: whoever leaves the oval comes back over the other side, this many metres inside
WHY = (10., 7.8)                                           # the lever: seconds without gravity, and how high a car floats


def curve(points, closed=False, step=.5):
    """A smooth line through the points, one point every half metre."""
    p = np.array(points, float)
    if closed: p = np.vstack([p, p[0]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    return CubicSpline(s, p, bc_type='periodic' if closed else 'natural')(np.linspace(0, s[-1], ceil(s[-1] / step) + 1))


# ---- Four ways in
names = ['Left Cheek', 'Right Cheek', 'Chin', 'Forehead']
roads = [
    [(-248, 84), (-212, 60), (-188, 14), (-140, 12), (-96, 6), (-54, 18), (-15, 7)],
    [(246, 78), (208, 50), (184, 6), (136, 12), (94, -4), (50, 12), (16, 3)],
    [(-92, -222), (-102, -196), (-74, -168), (-52, -126), (-64, -84), (-28, -50), (-7, -14)],
    [(28, 232), (46, 200), (6, 166), (18, 122), (-8, 86), (12, 46), (4, 15)]]
paths = [curve(p) for p in roads]
gates = [(-257, 90, -34), (255, 85, -144), (-89, -231, 109), (23, 241, -60)]       # a rocket arch behind every landing place: x, y, the way through

# ---- The face
eyes = [(-108, 100, 44), (108, 100, 44)]                   # big craters: x, y, radius of the rim
holes = [(-212, 130, 22), (-212, -26, 20), (-160, -42, 18), (-172, -150, 24), (-60, 212, 17), (-66, 56, 12), (68, 48, 12), (206, 134, 25), (262, -10, 17), (74, -66, 18), (214, -94, 27), (162, -140, 22), (48, -106, 13)]
WALL = .5                                                  # how steep the inside of a crater gets, right under its rim. 27 degrees
brows = [curve([(s * 60, 164), (s * 84, 174), (s * 112, 178), (s * 140, 172), (s * 160, 160)]) for s in (-1, 1)]
BROW = (7.4, .46)                                          # height, and how steep both sides are
GRIN = (0, 40, 196, -146, -34)                             # part of a circle: middle, radius, from and to in degrees
MOUTH = (6., 18., 6.6)                                     # flat in the middle, width of each side, depth
teeth = [-108, -85, -62]                                   # three teeth stand in the grin. Road 3 crosses the first one
TOOTH = (13., 5.2, .44)                                    # length of the top, height, slope to the next one
ramp = (104, -206, 180, 10.5)                              # the ski jump on the chin: lip x, y, heading, height
kickers = [(-74, -28), (88, 28), (-160, 66), (166, 74), (120, -52), (-36, 72), (-238, -76), (246, -58), (-34, 172), (-108, -62), (100, -88), (-30, -192), (200, -40), (-250, 30), (-6, -118)]

# ---- Few things stand in the way
lever = (156, -24)
burp, catch, FLIGHT = (-196, -92), (92, 91), 10.           # the launcher, where it drops you, seconds in the air
jumper = (-14, -232)                                       # he landed in 1974 and shows how far you flew
race_in = (-176, 176, -40)                                 # where Black Run lands. Nothing follows the moon, so there's no gate out
sea = (246, -176, 30)                                      # where the column of sea will stand in the last fight

# ---- Where towers fit best. Same groups, numbers and kinds as on the other maps
groups = [
    Group('Chin bend pair', 'pair', -44, -98, 115, (0, 0)),
    Group('Cheek pair', 'pair', -164, 40, 10, (1, 1)),
    Group('Dimple three', 'trio', -112, -26, 90, (1, 1, 1)),
    Group('Nose four', 'quad', 46, -16, 45, (2, 1, 1, 2)),
    Group('Lever pair', 'pair', 152, 42, 0, (2, 2)),
    Group('Chin pair', 'pair', -134, -198, 90, (3, 3)),
    Group('Mouth pair', 'pair', -92, -94, 120, (3, 3)),
    Group('Bridge three', 'trio', 30, 78, 30, (4, 3, 3)),
    Group('Brow pair', 'pair', -4, 142, 110, (4, 4)),
    Group('Hairline pair', 'pair', 48, 180, 35, (4, 4))]
pads = [[(-38, 40), (40, 40), (-46, -26)], [(-232, 42)], [(204, 84), (102, -32), (222, 14)], [(-24, -86), (-104, -160)], [(-32, 108), (10, 200)]]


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
chests = [('Left cheek crater', -172, -150), ('Right cheek crater', 162, -140), ('Forehead crater', -60, 212)]      # they come loose when the lever goes back from WHY. Each lies at the bottom of a crater without other loot
resets = [(0, -40, 90), (0, 40, 90), (-42, 6, 180), (42, 4, 0), (-212, 60, -40), (-150, 12, 0), (-96, 6, 0), (94, -4, 180), (184, 6, 110), (208, 50, 200), (-102, -196, 60), (-52, -126, 90), (-60, -84, 60), (46, 200, -110), (18, 122, -110), (-8, 86, -60),
          (-108, 100, -30), (108, 100, 210), (0, -156, 180), (120, -112, 200), (-120, -112, -30), (60, -206, 180), (-20, -206, 180), (-200, -190, 40), (200, 170, 220), (-230, -60, 20), (240, 30, 160), (240, -130, 150), (-180, 90, -20), (0, 180, -90)]
