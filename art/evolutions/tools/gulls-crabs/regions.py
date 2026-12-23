"""The atlas of the seagulls and the crabs, plus four small pictures in the strip that was still empty."""
import os
import runpy

_ART = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OLD = runpy.run_path(os.path.join(_ART, 'more-weapons', 'source', 'regions4.py'))['R']
NEW = {
    'sign': (512, 1792, 256, 256),      # MAX. 3 CRABS
    'tag': (768, 1792, 256, 256),       # FOR SALE, 1 FRY
    'knit': (1024, 1792, 256, 256),     # the burglar's wool, tiles sideways
    'plank': (1280, 1792, 256, 256),    # spare: plain planks for the back of the sign
}
R = {**OLD, **NEW}
