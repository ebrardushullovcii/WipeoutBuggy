# Atlas layout of Slip and slide, 4096 x 4096, origin top left. name: (x, y, w, h)
# Top left: own swatches and art. Top right: the vampire's atlas. Bottom left: the snowman's. Bottom right: the ice run.
import importlib.util, os
_ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_ART, path)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
_vampire, _snowman = _load('last-weapons/source/regions.py', 'vampire'), _load('more-weapons/source/regions5.py', 'snowman')
# swatches: name: (bottom, top, roughness, metallic). The colours of both parents, plus frozen sunscreen
SW = dict(_vampire.SW); SW.update({k: v for k, v in _snowman.SW.items() if k in ('snow', 'snowdk', 'ice', 'icedk', 'carrot', 'fever', 'coal', 'maroon')})
for _k in ('ball1', 'ball2', 'ball3', 'ball4', 'xblack', 'bone', 'joey', 'ply', 'plydk', 'fur', 'furdk', 'furlt', 'ghost', 'ghostdk'): SW.pop(_k)
SW.update({'cream': ('efdcb4', 'fffaf0', .30, 0), 'coffin': ('6a1630', 'b0324c', .22, 0), 'coffindk': ('3a0a1c', '6a1a30', .28, 0), 'frost': ('8fd4f2', 'f4fcff', .14, 0), 'frostdk': ('3fa4dc', 'a2def8', .12, 0),
           'spray': ('d4f0ff', 'ffffff', .5, 0), 'bat': ('141a34', '34406e', .34, 0), 'membrane': ('a01838', 'ee4a62', .36, 0), 'string': ('f2e4c4', 'ffffff', .6, 0)})
R = {k: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, k in enumerate(SW)}; assert len(SW) <= 64, len(SW)
R.update({
    'lid': (0, 768, 1024, 512), 'n13': (1024, 768, 512, 512), 'eye': (1536, 768, 512, 512), 'buried': (0, 1280, 1024, 256), 'games': (1024, 1280, 1024, 256),
    'c13': (0, 1536, 256, 256), 'c10': (256, 1536, 256, 256), 'c99': (512, 1536, 256, 256), 'c1': (768, 1536, 256, 256), 'trim': (0, 1792, 1024, 256), 'bib': (1024, 1536, 512, 512), 'batlogo': (1536, 1536, 512, 512),
    'run': (2048, 2048, 2048, 512), 'run2': (2048, 2560, 2048, 512), 'wall': (2048, 3072, 1024, 512), 'outer': (2048, 3584, 1024, 512), 'wing': (3072, 3072, 512, 512), 'quilt': (3584, 3072, 512, 512)})
for _m, (_x, _y) in ((_vampire, (2048, 0)), (_snowman, (0, 2048))):
    for _k, (_a, _b, _w, _h) in _m.R.items(): R.setdefault(_k, (_a + _x, _b + _y, _w, _h))
