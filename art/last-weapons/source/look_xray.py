# Quick look at the X-ray bodies next to their owners, front, back and side -> work/scene_look_xray.blend
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py')).read())
D = bpy.data
S = begin()
collection('look')
studio()
out = []
for i, (f, c) in enumerate((('surfer-last', 'Surfer_Zapped'), ('breaker-last', 'Breaker_Blowdry'))):
    with D.libraries.load(ROOT + '/%s.blend' % f) as (a, b):
        b.objects = a.objects
    o = [q for q in b.objects if q]
    for q in o:
        S.collection.objects.link(q)
    arm = next(q for q in o if q.type == 'ARMATURE')
    for t in arm.animation_data.nla_tracks:
        t.mute = t.name != c
    S.frame_set(3)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for k, (z, want) in enumerate(((-20, False), (-20, True), (160, True), (70, True))):
        for q in o:
            if q.type == 'MESH' and (q.parent == arm or q.find_armature() == arm) and q.name.startswith('XRay') == want:
                m = D.meshes.new_from_object(q.evaluated_get(dg))
                m.transform(T((k * (2.4 if i == 0 else 3.0), 0, -3.4 * i), (6, 0, 0)) @ T(r=(0, 0, z)) @ q.matrix_world)
                out.append(m)
                if want and k == 1:
                    print('RESULT', q.name, tris(q))
    for q in o:
        q.hide_render = True
for m in out:
    COL.objects.link(D.objects.new('v', m))
c = D.cameras.new('c')
c.type = 'ORTHO'
c.ortho_scale = 12.4
o = D.objects.new('c', c)
COL.objects.link(o)
S.camera = o
o.location = (4.3, -40, -.55)
o.rotation_euler = (pi / 2, 0, 0)
S.render.resolution_x, S.render.resolution_y = 1800, 950
bpy.ops.wm.save_as_mainfile(filepath=WORK + '/scene_look_xray.blend', compress=False)
