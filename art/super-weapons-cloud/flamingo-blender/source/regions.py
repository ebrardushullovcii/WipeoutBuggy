# Atlas layout of the Flamingo blender, 4096 x 4096, origin top left. name: (x, y, w, h)
# Top left: own paint swatches and art. Top right: the atlas of the two parents, so the saw fish and the flamingo keep their colours.
import importlib.util, os
_ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_ART, path)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
_parents = _load('more-weapons/source/regions5.py', 'parents')
# swatches: name: (bottom, top, roughness, metallic). The colours of the parents, plus ballet pinks
SW = dict(_parents.SW)
SW.update({
    'satin': ('e0567e', 'ffb3c8', .22, 0), 'satindk': ('b8305e', 'f07aa0', .26, 0), 'lid': ('8a2fa8', 'e58ae0', .26, 0), 'lash': ('10121f', '232a44', .4, 0),
    'plume': ('dfe9f2', 'ffffff', .5, 0), 'weld': ('d81f68', 'ff62a0', .16, 0), 'pearl': ('e8dcc8', 'ffffff', .12, .1), 'gem': ('d80f4a', 'ff6f9a', .06, 0),
    'streak': ('ffe3ee', 'ffffff', .4, 0), 'pastel': ('2fae9f', '8fead6', .24, 0), 'pasteldk': ('0b6b66', '2aa596', .28, 0), 'shake': ('f26a9a', 'ffc3d6', .22, 0)})
R = {k: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, k in enumerate(SW)}
R.update({
    'eye': (0, 768, 512, 512), 'dizzy': (512, 768, 512, 512), 'dial': (1024, 768, 512, 512), 'crest': (1536, 768, 512, 512),
    'sash': (0, 1280, 2048, 192), 'tulle': (0, 1472, 1024, 512), 'bladeart': (1024, 1472, 1024, 256), 'brand': (1024, 1728, 1024, 256),
    'body': (0, 2048, 2048, 1024), 'fishart': (0, 3072, 1024, 1024), 'roll': (1024, 3072, 512, 512), 'swirl': (1536, 3072, 512, 512), 'marks': (1024, 3584, 512, 512), 'tuluf': (1536, 3584, 512, 512)})
for _k, (_a, _b, _w, _h) in _parents.R.items(): R.setdefault(_k, (_a + 2048, _b, _w, _h))
