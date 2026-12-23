"""What the sneaking forest's scripts share. The modelling tools are the ones of the dam's last ride, which are only read.

Metres, Z up. The origin is on the ground between the feet, and a fir walks towards -Y."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); RIDE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'map-dam', 'pieces', 'last-ride', 'source')); sys.dont_write_bytecode = True
for p in (RIDE, HERE): p in sys.path or sys.path.insert(0, p)
from kit import *
import kit

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); RACE = os.path.normpath(os.path.join(HOME, '..', '..')); os.makedirs(HOME + '/work', exist_ok=True)
LIFT = 2.55                                             # how much higher the crown is when it stands on its feet
HIP, THIGH, SHIN, WIDE = 3.40, 1.56, 1.56, .66          # legs: height of the hip, lengths, half the distance between them
ANKLE = .30
EYE = V((.80, -2.42, 5.90)); EYE_R = .66                # where the eyes sit when it stands
NOSE, MOUTH = V((0, EYE.y - .52, EYE.z - .42)), V((0, EYE.y - .72, EYE.z - 1.0))
SHOULDER = V((1.75, -.75, 5.50)); UPPER = 1.55
SNEAK, SNEAK_WAY, RUN, RUN_WAY = 40, 3.4, 14, 5.0       # frames of a loop with two steps, and how many metres it goes in that time


def materials():
    """The last ride's materials, drawn from the front only, and one for the thin leaves, which have to be two-sided in the game."""
    M = kit.materials() + [brush.painted('Fir leaves two-sided', 0, .64)]
    for i, m in enumerate(M): m.use_backface_culling = i < 3
    return M
