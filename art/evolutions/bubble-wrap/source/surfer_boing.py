# What Bubble Wrap does to an attacker: flat against it like a fly on a windscreen, thrown back, down on his bottom, and little birds.
# One clip on the shared skeleton, so all six looks can play it. python surfer_boing.py -> surfer-boing.blend and .glb
import os
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/bubble_wrap.py', encoding='utf8').read())
import sys; _a = sys.argv; sys.argv = ['x']; NS = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}; exec(open(NS['__file__'], encoding='utf8').read(), NS); sys.argv = _a
NS['ART'] = ART; arm = NS['library'](); kip = next(o for o in bpy.data.objects if o.type == 'MESH' and (o.parent == arm or o.find_armature() == arm)); S = bpy.context.scene; S.render.fps = 24
F0 = ((0, 0, 0),) * 2
# body, at, spine, chest, head, upper arms, forearms, thighs, calves, feet. Right side first; he looks towards -Y, where the bubble is
SPLAT = ((4, 0, 0), (0, 0, 0), (-4, 0, 0), (-4, 0, 0), (-6, 9, 14), ((-.88, -.10, .42), (.88, -.10, .30)), ((-.42, -.12, .92), (.62, -.12, .80)), ((-.72, -.10, -.70), (.62, -.10, -.78)), ((-.42, -.02, -.92), (.50, -.02, -.86)), ((10, 0, -50), (10, 0, 50)))
FLUNG = ((-46, 0, 0), (0, 1.25, 0), (16, 0, 0), (14, 0, 0), (20, 0, 0), ((-.36, -.90, .20), (.36, -.90, .20)), ((-.20, -.96, .26), (.20, -.96, .26)), ((-.24, -.95, .10), (.24, -.95, .02)), ((-.14, -.96, -.06), (.14, -.96, -.16)), ((-10, 0, -10), (-10, 0, 10)))
SIT = ((-16, 0, 0), (0, 2.45, 0), (10, 0, 0), (8, 0, 0), (6, 0, 0), ((-.84, -.30, .34), (.84, -.30, .34)), ((.52, -.22, .82), (-.52, -.22, .82)), ((-.42, -.90, .02), (.42, -.90, .02)), ((-.20, -.96, -.18), (.20, -.96, -.18)), ((4, 0, -24), (4, 0, 24)))
def mix(p, q, t):
    if isinstance(p[0], (int, float)): return tuple(x + (y - x) * t for x, y in zip(p, q))
    return tuple(mix(x, y, t) for x, y in zip(p, q))
def boing(f):
    t = f - 1; a = smoothstep(6.5, 11, t); c = smoothstep(13, 17, t); w = 1 - smoothstep(29, 36, t); q = mix(mix(SPLAT, FLUNG, a), SIT, c); body, pos, sp, ch, hd, ua, fa, th, ca, ft = q
    y = -.55 * keys(t, [(0, .25), (2, 1), (6, .92), (8, 0)]) if t < 8 else 2.45 * min(1, (t - 8) / 9); j = sin(t * 3.1) * max(0, 1 - t / 7)     # sinks in with the skin of the bubble, frame for frame
    if t > 17: v = (t - 17) * .62; hd = (hd[0] + 9 * cos(v) * w, 15 * sin(v) * w, 24 * sin(v - 1) * w); sp = (sp[0], 5 * sin(v) * w, 0)
    ua = tuple((x + .05 * j * s, m, z) for (x, m, z), s in zip(ua, (-1, 1))); NS['pose'](arm, body, (0, y, 0), sp, ch, hd, ua=ua, fa=fa, th=th, ca=ca, foot=ft)
    h = keys(t, [(0, .10), (2, .20), (7, .14)]) if t < 7.5 else max(0, .14 + 1.15 * sin(pi * (t - 7.5) / 9.5)) if t < 17 else .16 * max(0, sin(pi * (t - 17) / 5)) if t < 22 else 0
    p = arm.pose.bones['pelvis']; p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, h - NS['lowest'](arm)))
S.frame_set(1); clip(arm, 'Surfer_Boing', 37, boing, 1); rest(arm)
for a in bpy.data.actions: a.use_fake_user = True
S.frame_start, S.frame_end = 1, 37; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); TD = {'__name__': 'tidy', '__file__': 'x'}; exec(_read('super-weapons/source/tidy.py'), TD); TD['tidy_save'](HOME + '/surfer-boing.blend')
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (arm, kip)]; bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-boing.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
print('OUT', kip.name, tris(kip), [o.name for o in bpy.data.objects])
