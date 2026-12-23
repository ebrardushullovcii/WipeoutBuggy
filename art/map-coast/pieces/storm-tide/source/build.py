"""Builds everything: python build.py  -> storm-tide.blend with the full models and storm-tide-light.blend with the lighter ones."""
import json
import time

from cheese_moves import *
from wave import *
from barry import barry, barry_clips, barry_rig

# piece: (maker, rig, clips, the clip and frame it stands in, where it stands in the file)
PIECES = {'Big Cheese': (big_cheese, cheese_rig, cheese_clips, ('Cheese_Watch', 1), (0, 0)), 'Storm Wave': (storm_wave, wave_rig, wave_clips, ('Wave_Run', 1), (60, 0)), 'Barry Barometer': (barry, barry_rig, barry_clips, ('Barry_Puff', 31), (32, -12)),
          **{'Giant Popcorn %d' % i: (lambda l=0, i=i: popcorn(i, l), None, None, None, (28 + 4 * i, -20)) for i in (1, 2, 3)}}


def assemble(levels, file):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; s.unit_settings.system = 'METRIC'; s.frame_end = 121; table = {}
    for name, (make, rigs, clips, stand, (x, y)) in PIECES.items():
        rig = rigs() if rigs else None
        if rig: rig.location = (x, y, 0); clips(rig)
        for l in levels:
            t = time.time(); more = [number(k, l) for k in SCORES] if name == 'Big Cheese' and l < 3 else []
            for p in [make(l)] + more:
                o = p.build(rig, p.name + ('_LOD%d' % l if l else '')); o.location = (0, 0, 0) if rig else (x, y, 0); hide = l > 1 or p in more and p.name != 'Score 8'; o.hide_set(hide); o.hide_render = hide; table[o.name] = len(o.data.polygons)
            print('%-26s %6d triangles  %.1f s' % (name + ' %d' % l, table[name + ('_LOD%d' % l if l else '')], time.time() - t), flush=True)
        if rig: play(rig, *stand)
        if name == 'Storm Wave' and 0 in levels: o = solid().build(); o.location = (x, y, 0); o.hide_set(True); o.hide_render = True; table[o.name] = len(o.data.polygons)
    for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, file), compress=True); return table


if __name__ == '__main__':
    os.makedirs(ROOT + '/work', exist_ok=True); part = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if part in ('all', 'full'): json.dump(assemble((0,), 'storm-tide.blend'), open(ROOT + '/work/full.json', 'w'))
    if part in ('all', 'light'): json.dump(assemble((1, 2, 3), 'storm-tide-light.blend'), open(ROOT + '/work/light.json', 'w'))
