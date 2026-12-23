"""What the toll booth's scripts share. The modelling tools are the ones of the dam's last ride, which are only read.

Metres, Z up. Fronts face -Y, towards the cars that come. The road is towards -X of the booth."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); RIDE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'map-dam', 'pieces', 'last-ride', 'source')); sys.dont_write_bytecode = True
for p in (RIDE, HERE): p in sys.path or sys.path.insert(0, p)
from kit import *
import kit

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); RACE = os.path.normpath(os.path.join(HOME, '..', '..')); os.makedirs(HOME + '/work', exist_ok=True)
GONE = .001
STATION, RIGHT = 1831., 16.2                            # the barrier's place on the road, and the booth's middle to the right of it
DECK = 1.5                                              # the booth's floor above the ground in its middle. The road climbs here
HIT = 64                                                # frame of Toll_Wake in which the first car reaches the paper
CORAL = 'e4513a'
NAVY, NAVY2, JOHNS, SKIN, BLUSH, GOLD2 = '31566b', '24404f', 'd8473c', 'eba982', 'f07f68', 'ffc93a'
def spring(f, at_, speed=.6, fade=6.): return 0. if f < at_ else exp(-(f - at_) / fade) * cos((f - at_) * speed)
def lin(f, a, b): return clamp((f - a) / (b - a))


def materials():
    """The last ride's materials, drawn from the front only."""
    M = kit.materials()
    for i, m in enumerate(M): m.use_backface_culling = i < 3
    return M
