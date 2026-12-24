"""Off-Piste, the ski valley, in plain shapes: where everything stands. Metres, +X east, +Y north, the tank in the middle.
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
OVAL = (300, 255)                                          # inside this you play. A bank runs round it
FLOOR, TANK, RIM = 6., 12., 42.                            # height of the valley floor, of the tank's hill over the sea level, and how far the rim rises over the floor


def curve(points, closed=False, step=.5):
    """A smooth line through the points, one point every half metre."""
    p = np.array(points, float)
    if closed: p = np.vstack([p, p[0]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    return CubicSpline(s, p, bc_type='periodic' if closed else 'natural')(np.linspace(0, s[-1], ceil(s[-1] / step) + 1))


def polar(deg, r): return r * cos(radians(deg)), r * sin(radians(deg))


# ---- Four ways in, one gondola station each. Every road runs down the lower half of one slope, so an avalanche also hits those who stay on the road
names = ['Blue run', 'Red run', 'Black run', 'The run nobody has named']
roads = [
    [(-216, 150), (-184, 114), (-160, 68), (-126, 42), (-92, 44), (-44, 33), (-11, 9)],
    [(214, 148), (206, 106), (182, 66), (148, 42), (110, 40), (54, 33), (13, 6)],
    [(-190, -168), (-150, -146), (-100, -156), (-60, -150), (-40, -122), (-37, -86), (-30, -44), (-9, -10)],
    [(200, -160), (160, -155), (116, -165), (84, -150), (70, -118), (75, -82), (56, -42), (13, -6)]]
paths = [curve(p) for p in roads]
STATION = (22., 14.)                                       # a gondola station: 22 m between its two posts, which lets two cars pass, and 14 m deep

# ---- The trick: six slopes that slide when you land on them after a real jump.
# name, direction from the tank, how far out the lip is that throws you onto it, how high the lip is, where the loaded snow begins and ends after the lip, where the snow stops
slopes = [('West slope', 162.5, 230, 5.5, 6, 70, 104), ('North slope', 90, 214, 5.5, 6, 70, 104), ('Ski jump slope', 57.5, 224, 9., 10, 84, 104),
          ('East slope', 16.4, 246, 5.5, 6, 70, 112), ('South-east slope', -64.4, 224, 5.5, 6, 70, 104), ('South-west slope', -107, 214, 5.5, 6, 70, 104)]
SLOPE_W = 46.                                              # how wide they are
JUMP_TOP = 52.                                             # the ski jump: metres from its lip back up to the top of the run
FENCE = 3.                                                 # a low fence at the foot of every slope. It breaks, so it isn't solid

# ---- The way of the snowman's head: a ring with a groove, once and a half round
ring = curve([polar(a, r) for a, r in [(0, 97), (24, 104), (45, 131), (68, 148), (90, 150), (115, 150), (140, 150), (162, 152), (180, 152), (198, 152), (222, 150), (245, 148), (270, 148), (295, 143), (318, 126), (338, 104)]], True)
head_circle = (-22, 10, 136)                               # x, y, radius: the plain circle closest to that ring, for the game's table. 22 m clear of solid things, 11 m of tower squares
snowman = (-60, 262, 12., 40.)                             # x, y, radius, height. Outside the bank, so nobody runs into it
HEAD = (12., 18.)                                          # how thick the head is at the start and at the end

# ---- Hotel Igloo: ten round domes, a ramp from every side. All of them are ground, so nothing can catch a car
igloos = [(128, -12), (156, -9), (184, -4), (213, 2), (142, -39), (170, -36), (198, -31), (227, -26), (184, -64), (212, -59)]
IGLOO = (13.5, 4.3)                                        # radius and height
rink = (-92, -22, 35, 25)                                  # ice, x, y, half its length, half its width

# ---- Two chairlifts. They pick surfers up on the rim, carry them over the towers and drop them before the tank's hill: from, to
lifts = [(polar(119, 246), polar(119, 72)), (polar(-86.5, 238), polar(-86.5, 76))]
LIFT = (12.5, 4.6)                                          # height of a mast, and how far the seat hangs under the rope
MOGULS = [(12, -172, 40, 30), (-150, 186, 34, 24)]         # fields of small bumps: x, y, half the size

kickers = [(-44, 121), (-228, 10), (-194, -56), (-236, -100), (-108, -186), (150, -196), (42, 186), (248, 128), (268, 26), polar(119, 170), polar(119, 216), polar(-86.5, 118), polar(-86.5, 206), (70, -22), (-124, -118), (186, 182), (-28, 90)]
KICKER = (12., 2.3)                                        # radius and height, the same as the cones on the other maps
cannon, catch, FLIGHT = (-186, -14), (75, 36), 7.5          # the launcher, where it drops you, seconds in the air. It's the red run at the foot of the rim: smooth, and you roll out up the road. Farther out you fly over the edge of the map
lost_ski = (222, -99)                                      # even ground with loot, where the launcher used to drop you
race_out = (*polar(57.5, 292), 57.5)                       # the next race starts at the top of the ski jump
race_in = (*polar(162.5, 305), -17.5)                      # you come in over the west rim, straight above the west slope

# ---- Where towers fit best. Same groups, numbers and kinds as on the other maps. At least 16 m from the middle of a road, so nobody drives into them.
# Ten squares stand right beside the roads, so also a tower with a short range reaches them
groups = [
    Group('Tank pair', 'pair', 56, 6, 95, (0, 0)),
    Group('Blue pair', 'pair', -146, 118, 20, (1, 1)),
    Group('Piste three', 'trio', -72, 66, 90, (1, 1, 1)),
    Group('Valley four', 'quad', 8, 64, 45, (2, 1, 1, 2)),
    Group('Red pair', 'pair', 191, 121, 80, (2, 2)),
    Group('Black pair', 'pair', -148, -184, 160, (3, 3)),
    Group('Forest pair', 'pair', -198, -98, 90, (3, 3)),
    Group('Garage three', 'trio', 40, -64, 30, (4, 3, 3)),
    Group('Nameless pair', 'pair', 143, -141.5, 15, (4, 4)),
    Group('Hotel pair', 'pair', 116, -58, 60, (4, 4))]
pads = [[(-42, 2), (-62, -82), (-64, 15)], [(-184, 160)], [(150, 104), (178, 88), (83, 67)], [(-152, -129), (-49, -47)], [(102, -114), (178, -116)]]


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
resets = [(0, -44, 90), (0, 38, 90), (-42, -16, 180), (36, -14, 0), (-184, 114, -60), (-126, 42, -20), (-44, 33, -40), (206, 106, 240), (148, 42, 190), (54, 33, 210), (-150, -146, 0), (-40, -122, 80), (-30, -44, 60),
          (160, -155, 180), (70, -118, 90), (56, -42, 140), (-92, -22, 0), (0, 150, 0), (-150, 0, -90), (-60, -136, 70), (30, -146, 90), (98, 0, 90), (0, 180, -90), (-170, 54, -20), (184, 54, 200), (-52, -168, 70), (82, -170, 115), (222, -99, 200), (250, 70, 190), (-250, -40, 0)]
