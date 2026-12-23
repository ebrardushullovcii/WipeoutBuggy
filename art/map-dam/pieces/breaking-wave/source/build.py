"""Builds everything: python build.py  -> breaking-wave.blend, and breaking-wave-light.blend with the lighter versions. python build.py glb also writes work/<piece>.glb."""
import json
import time

from toys import *

CLIPS = {'Foam_Roll': 'FoamRoll', 'Foam_Break': 'FoamCrest', 'Curtain_Splash': 'FoamCurtain', 'Soap_Surf': 'SoapSurfer'}
# piece: (maker, rig, how far to the side it stands in the file)
PIECES = {**{'Foam Roll %d' % i: (lambda l, i=i: roll(i, l), roll_rig, (i - 2) * 30, 0) for i in (1, 2, 3)}, **{'Foam Crest %d' % i: (lambda l, i=i: crest(i, l), crest_rig, (i - 1.5) * 30, 60) for i in (1, 2)},
          'Foam Trail Thick': (lambda l: trail('Thick', l), None, -15, -36), 'Foam Trail Thin': (lambda l: trail('Thin', l), None, 15, -36), 'Foam Curtain': (lambda l: curtain(), curtain_rig, 0, 120),
          'Soap Surfer': (soap_surfer, soap_rig, 64, 0), 'Bubble Bath Bottle': (bottle, None, 76, 0), 'Found Sign': (found_sign, None, 92, 0)}


def actions(rig, name):
    """Every clip exists once. The other skeletons of the same kind play the same one."""
    kind = name.rsplit(' ', 1)[0] if name[-1].isdigit() else name
    make = {'Foam Roll': ('Foam_Roll', LOOP, tumble(ROLL, SLOTS, roll_more), True), 'Foam Crest': ('Foam_Break', LOOP, tumble(CREST, CREST_SLOTS), True), 'Foam Curtain': ('Curtain_Splash', CURTAIN['last'] - 1, curtain_pose, False), 'Soap Surfer': ('Soap_Surf', SURF, soap_pose, True)}[kind]
    if make[0] in bpy.data.actions: a = bpy.data.actions[make[0]]; ad = rig.animation_data_create(); t = ad.nla_tracks.new(); t.name = make[0]; st = t.strips.new(make[0], 1, a); st.name = make[0]; t.mute = True; ad.action = a; ad.action_slot = a.slots[0]; ad.action = None
    else: clip(rig, *make)
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'


def assemble(levels, file):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; s.unit_settings.system = 'METRIC'; s.frame_end = 73; table = {}
    for name, (make, rigs, x, y) in PIECES.items():
        if name == 'Foam Curtain' and levels != (0,): continue
        rig = rigs() if rigs else None
        if rig: rig.name = rig.data.name = name.replace(' ', '') + '_Rig'; rig.location = (x, y, 0); actions(rig, name)
        for l in levels:
            t = time.time(); p = make(l); o = p.build(rig, name + ('_LOD%d' % l if l else '')); o.location = (0, 0, 0) if rig else (x, y, 0); o.hide_set(l > 1); o.hide_render = l > 1; table[o.name] = len(o.data.polygons); print('%-24s %6d triangles  %.1f s' % (o.name, table[o.name], time.time() - t), flush=True)
        if rig: play(rig, next(t.name for t in rig.animation_data.nla_tracks), 1 if name != 'Foam Curtain' else 14)
    for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, file), compress=True); return table


if __name__ == '__main__':
    os.makedirs(ROOT + '/work', exist_ok=True); part = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if part in ('all', 'full'): json.dump(assemble((0,), 'breaking-wave.blend'), open(ROOT + '/work/full.json', 'w'))
    if part in ('all', 'light'): json.dump(assemble((1, 2, 3), 'breaking-wave-light.blend'), open(ROOT + '/work/light.json', 'w'))
