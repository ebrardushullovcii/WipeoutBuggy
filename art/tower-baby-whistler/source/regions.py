"""Whistler's baby lives in the empty lower quarter of the babies' map. Everything above it is unchanged from tower-babies."""
import importlib.util
import os

BABIES_SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tower-babies', 'source')
spec = importlib.util.spec_from_file_location('babies_regions', os.path.join(BABIES_SOURCE, 'regions.py')); babies = importlib.util.module_from_spec(spec); spec.loader.exec_module(babies)
# bottom colour, top colour, roughness
SWATCHES = {'pup': ('8f5238', 'bd7c56', .55), 'pupdark': ('43261f', '6b4033', .45), 'muzzle': ('bf8660', 'e6bb92', .6), 'capred': ('b0221b', 'ea4130', .5), 'plaster': ('d8976c', 'f2c09a', .7), 'seal': ('6a4632', '9c6a49', .4)}
OWN = {name: (i % 3 * 64, 768 + i // 3 * 96, 64, 96) for i, name in enumerate(SWATCHES)}
OWN.update(bibwhistler=(192, 768, 256, 256), eyepup=(448, 768, 224, 224), emblem=(672, 768, 160, 160), suit=(832, 768, 192, 192))
PX = {**babies.PX, **OWN}
R = {name: tuple(2 * v for v in box) for name, box in PX.items()}       # kit.py counts in 2048ths
