"""Pictures of the shirts. python crew.py team|captain|loose [width] [samples]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A_ = sys.argv[1:]; NAME = A_[0]; WID = int(A_[1]) if len(A_) > 1 else 900; SPP = int(A_[2]) if len(A_) > 2 else 10
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
import shirts
from stage import *
sc = bpy.context.scene; cpu(sc, SPP); OUT = HERE + '/../work/shot_crew-' + NAME + '.png'


def frozen(e, clip, f, parts, loc, yaw, extra=()):
    'a copy of somebody in one frame of a clip'
    a = e['arm']
    if clip in ('ShirtOn', 'ShirtProud'):
        if a.animation_data: a.animation_data.action = None
        for b, m in shirts.posed(a, shirts.CREW[e['name']][clip == 'ShirtProud'](f / 30)).items(): a.pose.bones[b].matrix_basis = m
    else:
        a.animation_data_create(); act = e['acts'][clip]; a.animation_data.action = act
        if act.slots: a.animation_data.action_slot = act.slots[0]
        sc.frame_set(f)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); M = Matrix.Translation(loc) @ Matrix.Rotation(radians(yaw), 4, 'Z')
    for o in parts: q = bpy.data.objects.new('copy', bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)); sc.collection.objects.link(q); q.matrix_world = M @ o.matrix_world
    for o, bone, p, w in extra: b = a.pose.bones[bone]; q = bpy.data.objects.new('copy', o.data); sc.collection.objects.link(q); q.matrix_world = M @ a.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ Matrix.Translation(p) @ Matrix.Rotation(radians(8), 4, 'X') @ Matrix.Scale(w, 4)


E, mats = shirts.everything(None, (0,)); L = shirts.loose(mats, sc.collection)
for n, e in E.items(): e['name'] = n
W = dict(small=(-6.6, 0), surfer=(-5.1, 0), kite=(-2.7, .3), breaker=(.1, 0), hunter=(3.6, 0), carrier=(7.3, .5))
if NAME == 'team':                                 # front, and the same six from behind
    CL = dict(small=('ShirtProud', 9), surfer=('ShirtProud', 26), kite=('Fall', 8), breaker=('ShirtProud', 26), hunter=('Run', 3), carrier=('ShirtProud', 12))
    for n, (x, y) in W.items():
        parts = [E[n]['body'], E[n][0]]; frozen(E[n], *CL[n], parts, (x, y, 0), 14 - x * 2); frozen(E[n], *CL[n], parts, (-x * 1.06, 7.5, 4.6), 194 + x)
    tgt = (.4, 0, 4.7); w = 17.6; h = .74
if NAME == 'captain':
    for i, (n, c, f, x) in enumerate((('surfer', 'ShirtOn', 6, -4.6), ('surfer', 'ShirtOn', 11, -2.9), ('surfer', 'ShirtOn', 20, -1.2), ('surfer', 'ShirtProud', 26, .7), ('breaker', 'ShirtProud', 26, 3.9))): frozen(E[n], c, f, [E[n]['body']] + ([E[n][0]] if i else []) + ([E[n]['captain']] if i > 2 else []), (x, 0, 0), 12)
    tgt = (.4, 0, 2.25); w = 12.2; h = .46
if NAME == 'loose':
    for n, c, f, x in (('surfer', 'Cheer', 12, -3.6), ('small', 'Run', 4, -2.0)): b, p, w_ = E[n]['cfg']['head']; frozen(E[n], c, f, [E[n]['body']], (x, 0, 0), 12, [(L['Shirt_Shrunk'], b, p, w_)])
    for x, yaw in ((.7, 18), (4.3, 165)): q = bpy.data.objects.new('copy', L['Shirt_Boss'].data); sc.collection.objects.link(q); q.location = (x, 0, 3.0); q.rotation_euler.z = radians(yaw)
    tgt = (.6, 0, 1.75); w = 11.4; h = .46
for o in list(sc.objects):
    if o.name.split('.')[0] != 'copy': o.hide_render = True
studio(sc, tgt, w, 0); around(OUT, tgt, w, 0, 5, (WID, int(WID * h)), sc)
