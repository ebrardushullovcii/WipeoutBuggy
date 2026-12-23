"""Where everything sits on this baby's own map, 1024 x 1024. The map of the other new babies is full."""
import importlib.util
import os

BABIES_SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tower-babies', 'source')
spec = importlib.util.spec_from_file_location('babies_regions', os.path.join(BABIES_SOURCE, 'regions.py')); babies = importlib.util.module_from_spec(spec); spec.loader.exec_module(babies)
COPIED = ('cream', 'white', 'navy', 'ink', 'orange', 'yellow', 'red', 'coral', 'gold', 'chrome', 'mouth', 'tooth', 'pink')     # the same paint as the others wear
# bottom colour, top colour, roughness, metallic
SWATCHES = {'suit': ('5a86dc', '9cc2ff', .72, 0), 'suitdark': ('2350a8', '3f74d0', .7, 0), 'shell': ('c9d8ee', 'fbfdff', .30, 0), 'walnut': ('4d2716', '7c4527', .42, 0), 'handwood': ('a8713c', 'e0ab6c', .5, 0), 'hair': ('0c1220', '26304a', .38, 0),
            'rubber': ('0d1119', '262c38', .6, 0), 'cheek': ('e2513a', 'f58a6c', .7, 0), 'ledgreen': ('1fae4a', '6bf07e', .3, 0), 'ledyellow': ('e0a410', 'ffe25a', .3, 0), 'ledred': ('c21f16', 'ff6a4a', .3, 0)}
PX = {name: ((i % 16) * 64, (i // 16) * 96, 64, 96) for i, name in enumerate(COPIED + tuple(SWATCHES))}
PX.update(eyemax=(0, 256, 320, 320), bibmax=(320, 256, 320, 320), cone=(640, 256, 256, 256), baffle=(0, 640, 256, 256), quilt=(256, 640, 256, 256), tie=(512, 640, 128, 256), label=(640, 640, 256, 160))
R = {name: tuple(2 * v for v in box) for name, box in PX.items()}       # kit.py counts in 2048ths
