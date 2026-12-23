# Puts both evolved car parts together as the game will: the vampire's coffin at level 5 with the ball in place of his parasol, and the snowman with the
# germ in place of his ice bag. Saves them to work/evolved-parts.blend, for the fit tests and the pictures: python run.py parts.py
import bpy, bmesh, os
from mathutils import Matrix
ROOT_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EVO = os.path.dirname(ROOT_); ART_ = os.path.dirname(EVO); D = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def load(file, root, keep=lambda n: True):
    with D.libraries.load(os.path.join(ART_, file)) as (a, b): b.objects = [n for n in a.objects if not n.startswith('Spot_')]
    r = next(o for o in b.objects if o.name == root); stay = [r] + [o for o in r.children_recursive if '_LOD' not in o.name and keep(o.name)]
    for o in list(b.objects):
        if o in stay: S.collection.objects.link(o)
        else: D.objects.remove(o)
    r.location = (0, 0, 0); return r
def cut(o, bone):       # the game scales the bone to nothing instead
    i = o.vertex_groups[bone].index; bm = bmesh.new(); bm.from_mesh(o.data); L = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[L].get(i, 0) > .5], context='VERTS'); bm.to_mesh(o.data); bm.free()
def under(o, p, bone=None):
    bpy.context.view_layer.update(); o.parent = p
    if bone: o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_parent_inverse = (p.matrix_world @ p.pose.bones[bone].matrix @ Matrix.Translation((0, p.data.bones[bone].length, 0))).inverted()
def rename(r, a, b):    # so that both play together
    for o in (r, *r.children_recursive):
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.name = t.name.replace(a, b)
c = load('last-weapons/sunscreen-slick.blend', 'Coffin', lambda n: not n.startswith('Bottle_') or n == 'Bottle_5'); up = D.objects['Seat_5'].location.z
for n in ('Count_Rig', 'Coffin_Base'): D.objects[n].location.z = up
cut(D.objects['Count_Mesh'], 'shade'); b = load('evolutions/strike/strike.blend', 'CountBall'); rename(b, 'CountBall_', 'Count_'); under(b, c); b.location.z = up; c.name = 'CoffinBall'
s = load('more-weapons/frost-exhaust.blend', 'Snowman'); cut(D.objects['Snowman_Mesh'], 'bag'); rig = D.objects['Snowman_Rig']
for t in rig.animation_data.nla_tracks: t.mute = True
p = load('evolutions/its-catching/its-catching.blend', 'Passenger'); rename(p, 'Passenger_', 'Snowman_'); under(p, rig, 'head'); s.name = 'SnowmanGerm'; bpy.context.view_layer.update(); print('OUT passenger at', [round(x, 4) for x in p.matrix_world.translation])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT_, 'work', 'evolved-parts.blend'), compress=True); print('OUT saved')
