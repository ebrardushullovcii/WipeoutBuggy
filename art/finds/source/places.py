"""Works out ../duck-places.json: the pole's foot and length on every car, so that the cushion stays above every weapon, also when it bounces."""
import json, os
TALL, LOW, AIR = 1.25, .12, .22      # cushion above the pole's end, how far the tassels hang below it, and room for the bounce
CARS = {      # foot, highest weapon or part within 0.72 m, nearest weapon to the pole, where it is
    'buggy': ((-.43, 1.21, 1.40), 3.36, .18, 'Behind the driver, on the rack leg'),
    'monster-truck': ((1.22, 1.04, 2.28), 3.73, .26, 'Left bed rail, front'),
    'motorcycle': ((.12, 1.05, 1.25), 2.45, None, 'On the tail, left of the fin. Height estimated, not tested with drivers')}
o = {n: dict(foot=f, pole_m=round(h + AIR - TALL + LOW - f[2], 2), throne=[f[0], f[1], round(h + AIR - TALL + LOW, 2)], duck=[f[0], f[1], round(h + AIR + LOW + .17, 2)], nearest_weapon_m=d, where=w) for n, (f, h, d, w) in CARS.items()}
json.dump(dict(note='Car space, Blender axes, metres, +X is the left side. Stretch Pole in Z to pole_m, stand Throne on throne, attach Duck to the bone Cushion.', cars=o), open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'duck-places.json'), 'w'), indent=1); print(json.dumps(o, indent=1))
