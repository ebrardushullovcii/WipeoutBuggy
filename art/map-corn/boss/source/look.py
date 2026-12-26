"""Quick pictures of the dressed van: python boss/source/look.py <step 0 to 3> [px] [samples], from art/map-corn. Reads art/bosses/surf-van.blend and changes nothing there."""
import sys
sys.path[:0] = ['boss/source', 'pieces/source']
from van_kit import *
import look

step, px, spp = [int(a) for a in sys.argv[1:4]] + [0, 800, 10][len(sys.argv) - 1:]
for i, (name, az, el, view, target, clip) in enumerate((('front', 38, 12, 30, (0, 3.5, 4.2), 'Drive'), ('back', 146, 20, 28, (0, 6, 4), 'Drive'))):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('../bosses/surf-van.blend')); s = bpy.context.scene; mat = county_paint()
    for o in list(s.objects):
        if o.type == 'MESH' and o.name.startswith('SV_S') and str(step) in o.name.split('_')[1][1:]: o.hide_render = False; continue
        if o.type != 'ARMATURE': o.hide_render = True
    for bone, p in kit(step).items():
        m = Model('Van_' + bone); m.parts[bone] = (p, None, V((0, 0, 0))); m.build(mat); print(bone, p.count())
    paint_all(); look.stage(target, view, az, el, px, 1.4, spp, 60); s.render.filepath = os.path.abspath(f'pieces/work/van{step}-{name}.png'); bpy.ops.render.render(write_still=True); print('OUT', name)
