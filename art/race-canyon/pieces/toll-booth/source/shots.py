"""Pictures in the race: what the player sees at a frame of Toll_Wake.

python shots.py <view> ... with view = <frame>[@km/h] for the driver's seat, or `asleep`, `salute` and `after` for a closer look      PCT, SPP and OUT are optional"""
import importlib.util
import json
from base import *
sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0)


def load(name, folder):
    """The camera, the car and the finished plants come from the scripts of the other two surprises."""
    keep = {k: sys.modules.pop(k) for k in ('base', 'act') if k in sys.modules}; p = os.path.join(RACE, 'pieces', folder, 'source'); sys.path.insert(0, p); s = importlib.util.spec_from_file_location(name, os.path.join(p, name + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.remove(p); sys.modules.update(keep); return m


if __name__ == '__main__':
    T = load('render_tools', 'bathtub'); T.HOME = HOME; F = load('shots', 'sneaking-forest'); T.open_race(); F.dress(); D = json.load(open(HOME + '/toll-booth.json')); G = {}
    for k, n in (('booth', 'Toll Booth'), ('paper', 'Toll Paper')): rig, o = T.link([n + ' rig', n], HOME + '/toll-booth.blend'); p = D[k]; rig.matrix_world = Matrix.Translation((p['x'], p['y'], p['z'])) @ rot('Z', p['yaw']) @ rot('Y', -p.get('roll', 0)); G[k] = rig
    car, cam = T.car(), T.camera(); near = dict(asleep=(-30, (-9.5, -14, 5.2), (-.5, 0, 4.6), 42), salute=(56, (-9.5, -14, 5.2), (-.5, 0, 4.6), 42), after=(112, (-8.5, 12.5, 6.2), (-1.0, 0, 4.5), 40))
    def show(f):
        g = f - HIT + 1; F.hold([(G['booth'], 'Toll_Wake' if f >= 1 else 'Toll_Sleep', f if f >= 1 else 45), (G['paper'], 'Toll_Paper' if g < 1 else 'Toll_Paper_Burst' if g <= 61 else 'Toll_Paper_Torn', 20 if g < 1 else g if g <= 61 else (g - 1) % 60 + 1)])
    for v in sys.argv[1:]:
        if v in near: f, e, a, o = near[v]; show(f); H = G['booth'].matrix_world; T.drive(car, cam, STATION - 2.4 - 26.4 * (HIT - f) / 30); T.look(cam, H @ V(e), H @ V(a), o); T.shoot(v); continue
        f, _, k = v.partition('@'); f = int(f); k = float(k or 95) / 3.6; show(f); T.drive(car, cam, STATION - 2.4 - k * (HIT - f) / 30); T.shoot(v.replace('@', '-'))
