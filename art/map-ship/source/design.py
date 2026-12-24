"""UNSINKABLE 7 in metres, +X is the bow, +Y is port (north). Everything that has a place on the ship stands here.

Plain gray shapes only: this is the version to drive before anybody makes a finished piece. docs/next-maps/ship.md has the idea behind it."""
from math import *
import sys
from pathlib import Path
import numpy as np, numba                                               # numba first: the coast's folder has a coverage.py that it would pick up
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE / '..' / '..' / 'map-coast' / 'source'))               # last, because it also has a land.py
from layout import Group                                                # the coast's 18 m tower groups

X0, X1, Y0, Y1 = -400, 400, -240, 240                                   # the ground, sea floor included
SEA = 0.; FLOOR = -8.; DECK = 12.6                                      # heights: water, sea floor, the troughs of the deck

# ---- The hull. The net hangs round it like a gutter you can drive in, 24 m wide
STERN, BOW, BEAM = -306, 312, 150
NET = 24.; NET_LOW = 8.4; NET_LIP = 13.4                                # width, height of its bottom and of its outer lip
def half_width(x):
    """Half the ship's width at x."""
    a, b = np.clip((np.asarray(x, float) - 150) / (BOW - 150), 0, 1), np.clip((-262 - np.asarray(x, float)) / (-262 - STERN), 0, 1)
    return BEAM * np.sqrt(1 - a ** 2.6) * np.sqrt(1 - b ** 3)
def outline(step=.5):
    x = STERN + (BOW - STERN) * (1 - np.cos(np.linspace(0, pi, 6000))) / 2; y = half_width(x)
    P = np.r_[np.c_[x, y], np.c_[x, -y][::-1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; at = np.arange(0, s[-1], step)
    return np.c_[np.interp(at, s, P[:, 0]), np.interp(at, s, P[:, 1])]

# ---- The long waves in the deck: PLEASE DO NOT IRON. Their crests run from side to side, so when the ship leans,
# loose things slide along the troughs all the way across
WAVE, LONG, BEND = 4.8, 46., .35

# ---- Four gangways, one on each quarter. Straight, 24 m wide, and they go on under water, so a surfing car can come back up
GANG_W, GANG_FALL = 24., .22                                            # width, metres down per metre
gangways = [(-198, 1), (188, -1), (-190, -1), (186, 1)]                 # x, side (1 is port)
names = ['Port back', 'Starboard front', 'Starboard back', 'Port front']; FROM_WAVE = [1, 4, 7, 11]
ROAD_START = 1.2                                                        # surfers land this high above the sea
def gang_edge(x): return float(half_width(x))                            # where it leaves the deck, seen from the middle line
def gang_y(x, z): return gang_edge(x) + (DECK - z) / GANG_FALL          # where it's this high
_y = [gang_y(x, ROAD_START) for x, _ in gangways]
roads = [
    [(-198, _y[0]), (-198, 172), (-198, 140), (-184, 110), (-128, 98), (-84, 104), (-40, 74), (-14, 26), (-5, 9)],
    [(188, -_y[1]), (188, -172), (187, -140), (178, -108), (142, -92), (96, -104), (46, -70), (24, -28), (8, -6)],
    [(-190, -_y[2]), (-190, -172), (-190, -142), (-200, -104), (-172, -66), (-150, -26), (-104, -14), (-52, -24), (-10, -5)],
    [(186, _y[3]), (186, 172), (185, 140), (175, 108), (138, 92), (92, 100), (50, 72), (29, 28), (8, 6)]]
def curve(pts):
    pts = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return CubicSpline(s, pts, bc_type='natural')(np.linspace(0, s[-1], ceil(s[-1] * 2) + 1))
paths = [curve(p) for p in roads]

# ---- Places
cake = [(126, 0, 74, 74, 17.), (126, 0, 44, 44, 21.5), (126, 0, 15, 15, 26.)]        # the Wedding Cake: x, y, size, height
pool = (-92, 58, 34, 17, .8)                                            # x, y, half sizes, depth
dry_pool = (-92, -62, 30, 15, 4.6)                                      # closed, too wet: a half-pipe from every side
helipad = (246, 0, 11, 5.)                                              # x, y, radius of the top, height
high_dive = (-92, -96, 16, 5.2)                                         # the lip of the ramp over the dry pool: x, y, width, height. You drive it towards port
funnel = (-176, 24, 13, 60)                                             # x, y, radius, height
# The water slide round the funnel. It starts at the pool side and leaves towards the tank, 20 m up
SLIDE_R, SLIDE_W, SLIDE_UP, SLIDE_RISE, SLIDE_END, SLIDE_OUT = 21., 11., .30, 20., -95., 12.      # middle radius, width, climb, height, where it leaves (degrees), straight end
SLIDE_FOOT = 5.9                                                        # up to this height above the deck it's solid ground
# Cabin Crescent: eight flat roofs in a bow round the stern, with chutes between them
stern_deck = (17.5, 78)                                                 # height, half width
crescent = [(s * a, h) for s in (1, -1) for a, h in ((15.5, 22.4), (28., 21.8), (40.5, 21.2), (53., 20.6))]      # degrees round (-330, 0), height of the roof
CRES_X, CRES_R = -330, 92
cabins = [(CRES_X + CRES_R * cos(radians(a)), CRES_R * sin(radians(a)), z, a) for a, z in crescent]
bottle = (-254, -114, 5)                                                # the launcher: x, y, radius of the trigger
catch = (92, -66); FLIGHT = 7.
# Upside-down lifeboats: ramps from every side. x, y
boats = [(-34, 124), (24, 126), (78, 128), (238, 98), (-46, -126), (62, -126), (112, -132), (238, -98)]
# Sun decks: low flat mounds between the waves
sundecks = [(-236, 112, 26, 18, 3.), (-138, -124, 26, 16, 3.), (252, 66, 18, 26, 3.), (252, -66, 18, 26, 3.)]
cones = [(-55, 30), (56, 8), (-214, -8), (188, 34), (188, -34), (-128, 20), (110, 62), (12, -112)]
gate = (-292, 0)                                                        # where the race from the dam lands. The arch stands here
race_exit = (300, 0)                                                    # where the race to the corn field leaves, over the bow

# ---- Tower squares, found by place.py on the finished ground and then written down. Same kinds, groups and numbers as on the other maps
kinds = [('Captain\'s table', 'pair', (0, 0)), ('Shuffleboard', 'pair', (1, 1)), ('Buffet', 'trio', (1, 1, 1)), ('Ballroom', 'quad', (4, 1, 1, 4)), ('Duty free', 'pair', (2, 2)),
         ('Laundry', 'pair', (3, 3)), ('Lost property', 'pair', (3, 3)), ('Karaoke bar', 'trio', (2, 3, 3)), ('Mini golf', 'pair', (4, 4)), ('Observation deck', 'pair', (4, 4))]
try: from squares import spots, pads, extra
except ImportError: spots, pads, extra = [], [[], [], [], [], []], []
groups = [Group(n, k, *q, r) for (n, k, r), q in zip(kinds, spots)]
def numbered():
    """Squares 01 to 35 in route order, as on every map: (route, x, y, heading, group number or 0)."""
    out = []
    for r in range(5):
        alone = [(r, a, b, 0., 0) for a, b in pads[r]]
        linked = [(r, a, b, t, i) for i, g in enumerate(groups, 1) for (a, b, t), q in zip(g.squares(), g.routes) if q == r]
        shared = [q for q in linked if len(set(groups[q[4] - 1].routes)) > 1]; own = [q for q in linked if q not in shared]
        out += alone + own + shared if r % 2 else shared + own + alone
    return out
sites = numbered() + [(0, x, y, 0., 0) for x, y in extra]               # 36 to 43: the ring round the tank, for surfers who leave the roads

lips = [(-92, -96, 90), (-160, 3, 0), (-242, 24, 15), (163, 0, 0)]      # the four launch markers of the coast: x, y, heading
resets = [(12, -38, 90), (0, 40, 270), (-40, 0, 0), (40, 0, 180), (-198, 128, -90), (187, -128, 90), (-190, -130, 90), (185, 128, -90), (-160, 100, 0), (-60, 90, -60),
          (60, 74, -120), (130, 100, 180), (150, -96, 180), (70, -88, 150), (-170, -56, 60), (-120, -16, 0), (-280, 0, 0), (-280, 40, -40), (-280, -40, 40), (-214, 60, -20),
          (-214, -60, 20), (206, 0, 180), (270, 0, 180), (208, 66, -130), (208, -66, 130), (-20, 140, -90), (100, 142, -90), (-20, -142, 90), (100, -144, 90), (-110, 140, -90)]
# ---- The rail round the deck: a low bumper, 1.1 m high. Its inner side throws a car back, its outer side is a ramp, so whoever is in the net can drive back over it.
# It's open where something throws you overboard on purpose: at the gangways, lifeboats, sun decks and the way in and out of the races
RAIL = 1.1; RAIL_AT = (-2.6, -2.35, -1.75, 1.3); RAIL_END = 4.      # height; metres from the edge: foot, top inside, top outside, end of the ramp; how long its ends slope
def gaps(line=None):
    """Where the rail is open: x, y on the edge of the deck and half the width of the gap."""
    L = outline() if line is None else line
    def edge(x, y): q = L[np.argmin(np.hypot(L[:, 0] - x, L[:, 1] - y))]; return round(float(q[0]), 1), round(float(q[1]), 1)
    return [(*edge(x, s * half_width(x)), GANG_W / 2 + 2) for x, s in gangways] + [(*edge(*q[:2]), 7.) for q in boats] + [(*edge(*q[:2]), 9.) for q in sundecks] + [(*edge(STERN, 0), 11.), (*edge(BOW, 0), 11.)]
# ---- The Ice Cube of wave 10, 12 m wide. It lies in a trough of the bow deck, which leads it from side to side
ICE = (208, 0, 12, .14)                                                # x, y, width, how much it rubs: enough to stay on board at 12 degrees
