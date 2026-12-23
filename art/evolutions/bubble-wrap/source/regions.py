# Atlas layout of Bubble Wrap, 2048 x 2048, origin top left. name: (x, y, w, h)
# Swatches at the same places and in the same colours as the bubble blower's in more-weapons. The film has a map of its own, because it is see-through.
import importlib.util, os
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'more-weapons', 'source', 'regions.py')
_s = importlib.util.spec_from_file_location('bubble', _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
SW = _m.SW
R = {k: _m.R[k] for k in SW}
R.update({'sticker': (0, 576, 512, 512), 'nopop': (512, 576, 640, 512), 'tape': (0, 1088, 1536, 192), 'tapeback': (1152, 576, 256, 256)})
