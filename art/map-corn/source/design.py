"""Crop Circle County in plain shapes: where everything stands. Metres, +X east, +Y north, the tank in the middle.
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
OVAL = (300, 255)                                          # inside this you play. A bank runs round it


def curve(points, closed=False, step=.5):
    """A smooth line through the points, one point every half metre."""
    p = np.array(points, float)
    if closed: p = np.vstack([p, p[0]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    return CubicSpline(s, p, bc_type='periodic' if closed else 'natural')(np.linspace(0, s[-1], ceil(s[-1] / step) + 1))


# ---- Four ways in. The roads start overgrown, like everything else
names = ['Stranded Bow', 'Bus Stop', 'County Fair', 'Barn Dance']
roads = [
    [(-262, 40), (-226, 58), (-186, 46), (-150, 58), (-108, 46), (-86, 12), (-62, -22), (-34, -34), (-13, -9)],
    [(212, -150), (178, -126), (168, -86), (134, -58), (100, -28), (66, -30), (36, -46), (13, -9)],
    [(-96, 236), (-70, 198), (-88, 156), (-54, 122), (-60, 84), (-26, 58), (-9, 13)],
    [(196, 176), (158, 164), (140, 124), (106, 104), (86, 66), (44, 46), (11, 11)]]
paths = [curve(p) for p in roads]
gates = [(-271, 36, 24), (219, -156, 142), (-104, 246, -52), (205, 179, -164)]   # an arch behind every landing place: x, y, the way through

# ---- The dry ditch, a half-pipe from west to east
ditch = curve([(-346, -34), (-255, -74), (-176, -46), (-92, -86), (0, -120), (92, -126), (176, -74), (250, -100), (346, -46)])
DITCH = (5., 15., 4.2)                                     # flat in the middle, width of each side, depth

# ---- Big jumps. Every roof reaches the ground on all four sides: x, y, direction of the ridge, length of the ridge, height
barns = [(-146, 8, 170, 26, 7.2), (62, -76, 110, 20, 6.6), (-46, -164, 155, 26, 7.2)]
BARN = .46                                                 # how steep the roofs are
greenhouses = dict(x=22, y=138, deg=12, gap=27., n=4, long=36, h=4.7)              # four round roofs in a row
ramp = (4, 214, 0, 10.5)                                   # the big ramp in the north: lip x, y, heading, height
kickers = [(-56, 32), (62, -12), (27, -66), (124, 24), (-206, 136), (232, 52), (-214, -140), (150, -178), (-120, -132), (-156, 150), (110, 206), (-236, -14), (252, -40), (24, -176), (236, 142)]

# ---- Few things stand in the way
scarecrow = (112, -168)
silo, catch, FLIGHT = (-196, -92), (166, 20), 6.8          # the launcher, where it drops you, seconds in the air
bow = (-326, 64, 8)                                        # UNSINKABLE 7, outside the playground
race_out, race_in = (286, 6, 0), (-300, 2, 0)

# ---- Crop circles that are there from the start: x, y, radius. They show the trick before anybody explains it
circles = [(-134, 200, 20), (166, 20, 21), (-206, -178, 19)]
CLEARING = 60.                                             # no corn this close to the tank
CORN, PATCH = 1.5, 3                                       # how high it stands, and the size of one patch that gets flattened. At 2.6 m, the first plan, it hides most surfers

# ---- The Harvest: 24 m wide, there and back
harvest = [curve([(-318, 108), (-150, 103), (-60, 93), (0, 87), (110, 97), (318, 88)]), curve([(262, -206), (100, -212), (-60, -214), (-240, -200)])]
COMBINE = (24., 18.)

# ---- Where towers fit best. Same groups, numbers and kinds as on the other maps
groups = [
    Group('Tank pair', 'pair', 55, 12, 5, (0, 0)),
    Group('Bow pair', 'pair', -212, 26, 100, (1, 1)),
    Group('Ridge three', 'trio', -104, 70, 90, (1, 1, 1)),
    Group('Ditch four', 'quad', 0, -77, 45, (2, 1, 1, 2)),
    Group('Scarecrow pair', 'pair', 146, -130, 100, (2, 2)),
    Group('Fair pair', 'pair', -108, 178, 100, (3, 3)),
    Group('Bend pair', 'pair', -94, 126, 30, (3, 3)),
    Group('Orchard three', 'trio', 12, 58, 30, (4, 3, 3)),
    Group('Greenhouse pair', 'pair', 118, 64, 10, (4, 4)),
    Group('Dance pair', 'pair', 168, 134, 130, (4, 4))]
pads = [[(-40, 14), (-41, -14), (40, -14)], [(-172, 72)], [(194, -118), (118, -14), (86, -50)], [(-48, 176), (-66, 60)], [(66, 40), (186, 200)]]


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
resets = [(0, -44, 90), (0, 38, 90), (-42, 0, 180), (42, 0, 0), (-226, 58, -20), (-150, 60, 0), (-80, 10, -65), (100, -28, 180), (168, -86, 100), (178, -126, 130), (-70, 198, -100), (-54, 122, -100), (-60, 84, -40),
          (86, 66, -130), (140, 124, -110), (158, 164, -140), (-255, -74, 0), (-92, -86, -20), (92, -126, 10), (250, -100, 20), (-40, 226, 0), (60, 236, 0), (240, 110, 200), (270, -10, 180), (-280, 100, -30), (-160, -200, 20), (40, -226, 0), (210, -200, 120), (166, 20, 200), (-120, -60, 60)]


