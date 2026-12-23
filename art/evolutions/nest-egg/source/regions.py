# Atlas layout of Nest Egg, 2048 x 2048, origin top left. name: (x, y, w, h)
# The swatches, eyes, star and race number are those of the rubber ducks in weapons-and-items, at the same places. The rest is new.
import importlib.util, os
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'weapons-and-items', 'source', 'regions.py')
_s = importlib.util.spec_from_file_location('ducks', _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
SW = _m.SW; KEEP = ('eye', 'eyemad', 'five', 'star', 'hazard')
R = {k: _m.R[k] for k in (*SW, *KEEP)}
R.update({
    'egg': (0, 576, 1024, 512), 'straw': (1024, 576, 512, 256), 'sack': (1536, 576, 512, 256), 'leaf': (1024, 832, 256, 256), 'chute': (1280, 832, 576, 576),
    'inside': (1024, 1088, 256, 256), 'plate': (0, 1088, 768, 192), 'chevron': (768, 1088, 256, 256), 'net': (0, 1280, 768, 128)})
