"""What the bathtub's scripts share. The modelling tools are the ones of the dam's last ride, which are only read.

Metres, Z up. The origin is the middle of the burst pipe's mouth and -Y is where the water shoots, which is where the road goes. The road lies towards -X."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); RIDE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'map-dam', 'pieces', 'last-ride', 'source')); sys.dont_write_bytecode = True
for p in (RIDE, HERE): p in sys.path or sys.path.insert(0, p)
from kit import *
import kit

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); RACE = os.path.normpath(os.path.join(HOME, '..', '..')); os.makedirs(HOME + '/work', exist_ok=True)
CORAL, BRASS, BRASS2, SEA, DEEP, SUDS = 'e4513a', 'd9973a', 'f3bd55', '35b4c4', '1a7f9a', 'f4fbfa'
SIZE, GROW = 1.35, 1.32                                  # Redwater's tub times 1.35 fits the pipe. In the air it grows by another 1.32, so you can read it from 50 m
WATER = -17.82                                          # the river in the gorge, below the pipe's mouth
HANG = V((-11.5, -7.4, 3.2)); SEAT = V((0, -.72, .62)) * SIZE     # where it hangs in the air, and where he sits in the tub
# The frames everything is timed to, at 30 a second
OUT, TOP, OPEN, LOOK, DROP, SPLASH, UP, END = 16, 38, 41, 63, 75, 92, 116, 151
LEAD = 3.7                                              # seconds before the car reaches the lip of the jump


def materials():
    """The last ride's materials, drawn from the front only."""
    M = kit.materials()
    for i, m in enumerate(M): m.use_backface_culling = i < 3
    return M
