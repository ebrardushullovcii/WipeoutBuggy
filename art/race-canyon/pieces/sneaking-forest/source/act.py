"""Who sneaks where, and what everybody does at a given moment. The same rules are in ../sneaking-forest.json for the game.

They see the first car coming. Far away: sneak. Closer: freeze. Too close: run, and be a tree again."""
import json
from base import *
sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0)

FIRST = 1578.                                           # station of the fir in front. All distances count from here
SEE, FREEZE, PANIC = 132., 64., 37.                     # metres between the first car and FIRST
#        mesh                    station  right  size  late  runs to (station, right)
CAST = (('Sneaky Fir Flowers',   1578,    16.6,  .97,  .00,  (1562, 27.5)),
        ('Sneaky Fir Stripes',   1586,    17.8, 1.05,  .12,  (1572, 24.5)),
        ('Sneaky Fir Flowers',   1594,    17.0,  .85,  .22,  (1586, 23.0)),
        ('Sneaky Fir Stripes',   1602,    18.4,  .94,  .10,  (1612, 24.0)),
        ('Sneaky Fir Kid',       1608.5,  16.6,  .60,  .55,  (1622, 25.0)))
AHEAD = 11.                                             # they start so many metres further up the road than where the table has them
def spot(a, u): return V([float(q) for q in R.cross(a, u)[:2]] + [0])
def yaw(d): return degrees(atan2(d.x, -d.y))
def turn(a, b, k): d = (b - a + 180) % 360 - 180; return a + d * k


def state(i, seconds, speed):
    """What fir i does when the first car has been closer than SEE for so many seconds: clip, frame, place, yaw."""
    n, a, u, size, late, (ea, eu) = CAST[i]; p, e = spot(a, u), spot(ea, eu); s = spot(a + AHEAD, u + 2.2); d = (p - s).normalized(); v = SNEAK_WAY * size * 30 / SNEAK; w_ = RUN_WAY * size * 30 / RUN; tf = (SEE - FREEZE) / speed + late; tp = (SEE - PANIC) / speed + late * .5; start = i * .23
    q = s + d * v * min(seconds, tf); face = yaw(d); away = e - q; run = away.length / w_
    if seconds < tf: return 'Fir_Sneak', int((seconds + start) * 30) % SNEAK + 1, q, face
    if seconds < tp: f = int((seconds - tf) * 30) + 1; return ('Fir_Freeze', f, q, face) if f <= 31 else ('Fir_Frozen', (f - 31) % 60 + 1, q, face)
    f = (seconds - tp) * 30 + 1
    if f <= 15: return 'Fir_Panic', int(f), q, turn(face, yaw(away), ease((f - 4) / 9))
    r = (f - 15) / 30
    if r < run: return 'Fir_Run', int(r * 30) % RUN + 1, q + away * (r / run), yaw(away)
    f = int((r - run) * 30) + 1; return ('Fir_Plant', f, e, yaw(away)) if f <= 31 else ('Fir_Peek', (f - 31) % 90 + 1, e, yaw(away))


def write():
    r = lambda p: dict(x=round(p.x, 2), y=round(p.y, 2)); firs = []
    for n, a, u, size, late, (ea, eu) in CAST: s, p, e = spot(a + AHEAD, u + 2.2), spot(a, u), spot(ea, eu); firs.append(dict(mesh=n, size=size, late=late, start=r(s), sneak_yaw=round(yaw(p - s), 1), sneak_speed=round(SNEAK_WAY * size * 30 / SNEAK, 2), run_to=r(e), run_speed=round(RUN_WAY * size * 30 / RUN, 2)))
    json.dump(dict(about='Metres, seconds and degrees in the space of race-canyon.blend. Heights come from the ground. Yaw turns the front, -Y. Distances are between the first car and `station`, along the road.', station=FIRST, sneak_at=SEE, freeze_at=FREEZE, panic_at=PANIC, firs=firs), open(HOME + '/sneaking-forest.json', 'w'), indent=1)
