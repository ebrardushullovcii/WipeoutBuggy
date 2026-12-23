"""Where the rings and the lifts float along the ride, and where passengers stand on the king's board. Checks everything against the map.

python places.py          reads ../../../finale.json, ../../../map-dam.blend and the king's board, writes ../last-ride.json"""
import json
from kit import *

T0, STEP, SLIDE, SPEED = 12., 2., 8., 31.               # first thing, seconds between things, how far the board slides, metres a second
RING_OUT, LIFT_OUT = 8., 13.                            # metres left or right of the path
ORDER = ['Ride Ring', 'Lift Sofa', 'Ride Ring', 'Lift Jetty', 'Ride Ring', 'Lift Fridge', 'Ride Ring', 'Ride Ring', 'Ride Ring', 'Lift Roof', 'Lift Washer', 'Lift Bathtub']     # from second 29 on the water is too shallow for rings
SIDE = [1, -1, 1, -1, 1, 1, -1, 1, -1, -1, 1, 1]        # 1 is to the right of the way you ride
SEATS = [(-.85, -3.62, 180), (.85, -4.18, 180), (-.15, -4.76, 180), (.8, 3.55, 0), (-.8, 4.1, 0), (.1, 4.65, 0)]
WHO = {'Lift Jetty': 'kip', 'Lift Sofa': 'coco', 'Lift Bathtub': 'finn', 'Lift Fridge': 'luna', 'Lift Washer': 'bo', 'Lift Roof': 'june'}

F = json.load(open(os.path.join(ART, 'map-dam', 'finale.json'))); B = np.array(F['board']); W = np.array(F['water_level'])
where = lambda t: V([float(np.interp(t, B[:, 0], B[:, i])) for i in (1, 2, 3)]); level = lambda t: float(np.interp(t, W[:, 0], W[:, 1]))


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, 'bosses', 'surfer-king', 'kings-board.blend'), load_ui=False); o = bpy.data.objects['Kings_Board']; seats = []
    for x, y, a in SEATS:
        ok, p, n, _ = o.ray_cast(V((x, y, 5)), V((0, 0, -1))); h = [o.ray_cast(V((x, y + d, 5)), V((0, 0, -1)))[1].z for d in (-.3, .3)]; assert ok
        seats.append(dict(x=x, y=y, z=round(max(p.z, sum(h) / 2) + .01, 3), yaw=a, pitch=round(clamp(degrees(atan2(h[1] - h[0], .6)) * (1 if a == 0 else -1), -9, 9), 1)))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, 'map-dam', 'map-dam.blend'), load_ui=False); s = bpy.context.scene
    for o in s.objects:                                 # water, weather, plants and the plain preview are nothing you can bump into
        if o.type != 'MESH' or o.name.startswith(('Lake preview', 'Lake • jade', 'Ultimate wave', 'Pond', 'King', 'Cloud', 'Sky')) or o.name.endswith('_LOD0'): o.hide_set(True); o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []; bad = 0
    jobs = [(T0 + STEP * i, k, d) for i, (k, d) in enumerate(zip(ORDER, SIDE))] if '--all' not in sys.argv else [(t, k, d) for t in np.arange(12, 37, 1) for k in ('Ride Ring', 'Lift Sofa') for d in (1, -1)]
    for t, kind, side in jobs:
        p = where(t); d = where(t + .1) - where(t - .1); d.z = 0; d.normalize(); right = V((d.y, -d.x, 0)); ring = kind == 'Ride Ring'; q = p + right * side * (RING_OUT if ring else LIFT_OUT); z = level(t); need = 3.0 if ring else 1.0; R = 5.4 if ring else 2.8; top = -99
        for a in range(0, 360, 30):
            for r in (0, .5 * R, R):
                e = q + V((r * cos(radians(a)), r * sin(radians(a)), 0)); hit = s.ray_cast(dg, V((e.x, e.y, z + 14)), V((0, 0, -1)), distance=80)
                if hit[0] and hit[1].z > top: top = hit[1].z; what = hit[4].name
        clear = z - top; near = min((V((*where(u).xy, 0)) - V((*q.xy, 0))).length for u in np.arange(7.6, 38, .1) if abs(u - t) > 1.2); fine = clear >= need and near > (9 if ring else 11); bad += not fine
        print('OUT %4.0f s  %-13s side %+d  water %.1f  %5.1f m deep (%s)  other parts of the ride %.0f m away  %s' % (t, kind, side, z, clear, what, near, 'ok' if fine else 'BAD'))
        e = dict(second=t, mesh=kind, x=round(q.x, 2), y=round(q.y, 2), yaw=round(degrees(atan2(d.x, -d.y)) + 180, 1) % 360, side='right' if side > 0 else 'left')
        if not ring: e['surfer'] = 'surfer-' + WHO[kind]
        out.append(e)
    if '--all' in sys.argv: return
    # can you get everything? From one side to the other in the time between two things
    want = [e['side'] == 'right' and 1 or -1 for e in out]; lane = [w * (5 if m == 'Ride Ring' else 6) for w, m in zip(want, ORDER)]; fast = max(abs(b - a) / STEP for a, b in zip(lane, lane[1:])); print('OUT getting everything needs a slide of %.1f m a second' % fast)
    note = "Seconds since the king was beaten, metres, +Y north. Height is the water level of that moment. yaw turns the piece's front, -Y, towards the board. A ring counts when the board passes within 6 m of its middle, a lift within 9 m. Seats are in the space of kings-board.blend, first come, first served."
    json.dump(dict(note=note, places=out, seats=seats), open(os.path.join(HOME, 'last-ride.json'), 'w'), indent=1); print('OUT', bad, 'problems'); [print('OUT seat', e) for e in seats]; assert not bad


main()
