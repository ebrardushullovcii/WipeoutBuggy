"""Loads a .blend, then its GLB again, and compares triangles, sizes, weights and every clip: python verify.py ice-pop|surfer-ice-pop"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source', 'verify.py'), encoding='utf8').read()
a = text.index('ONCE=(') + 6                     # clips that play once do not have to meet their first frame
text = text[:a] + "'_Burst','_Freeze'," + text[a:]
exec(text)
if sys.argv[-1] == 'surfer-ice-pop':             # the clips have to meet, and the feet must stay clear of the stick
    bpy.ops.wm.open_mainfile(filepath=R + '/surfer-ice-pop.blend'); s = bpy.context.scene
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); kip = next(o for o in bpy.data.objects if o.name.startswith('Kip')); kip.hide_set(False)

    def at(clip, f):
        for t in arm.animation_data.nla_tracks: t.mute = t.name != clip
        s.frame_set(f); e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get()); return [v.co.copy() for v in e.to_mesh().vertices]
    first = at('Surfer_IcePop', 1); far = lambda p, q: max((a - b).length for a, b in zip(p, q))
    for clip, f in (('Surfer_IcePop', 25), ('Surfer_IcePop_Freeze', 15), ('Surfer_IcePop_Bump', 1), ('Surfer_IcePop_Bump', 25)): print('OUT', clip, f, 'is %.4f m from the start of the loop' % far(first, at(clip, f)))
    low = [v for f in range(1, 25) for v in at('Surfer_IcePop', f) if v.z < .92]
    print('OUT feet reach to %.3f m from the middle, the stick is .165 wide. Lowest point %.2f m' % (min(abs(v.x) for v in low), min(v.z for v in low)))
