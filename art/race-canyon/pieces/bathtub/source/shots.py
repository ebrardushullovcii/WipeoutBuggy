"""Pictures in the race: what the player sees at a frame of the clip.

python shots.py <view> ... with view = <frame>[@km/h] for the driver's seat, or `hang`, `geyser` and `afloat` for a closer look      PCT, SPP and OUT are optional. The car is where it is when the clip starts LEAD seconds before the lip"""
from base import *
sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; sys.path.pop(0); import render_tools as T

if __name__ == '__main__':
    T.open_race(); rig, arm = T.piece(); car, cam = T.car(), T.camera()
    near = dict(hang=(56, (-9, 19, 4.4), (0, 0, 4.6), 42), geyser=(103, (-30, 25, -1.5), (0, -2, -7.4), 52), afloat=(END + 40, (-10.5, 3, -11.3), (0, 0, -16.4), 52))    # frame, eye and target seen from where the tub hangs, field of view
    for v in sys.argv[1:]:
        if v in near: f, e, a, o = near[v]; T.show(rig, arm, f); H = rig.matrix_world @ Matrix.Translation(V((HANG.x, HANG.y, 0))); T.drive(car, cam, R.J[2] - 95 / 3.6 * (LEAD - (f - 1) / 30) if v != 'afloat' else 1600); T.look(cam, H @ V(e), H @ V(a), o); T.shoot(v); continue
        f, _, k = v.partition('@'); f = int(f); k = float(k or 95); a = R.J[2] - k / 3.6 * (LEAD - (f - 1) / 30); T.show(rig, arm, f); T.drive(car, cam, a, float(os.getenv('SIDE', 0))); T.shoot(v.replace('@', '-'))
