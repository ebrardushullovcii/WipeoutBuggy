"""Small helpers for the valley's own pieces that move: shapes that each hang on one bone, a skeleton, clips and a photo. ../animals and ../hats use them."""
import sys
from math import *
from pathlib import Path
KIT = Path(__file__).resolve().parent; sys.path[:0] = [str(KIT), str(KIT.parents[1] / 'map-redwater/look')]
import bpy
from mathutils import Matrix, Vector as V
from brush import Batch, at, rgb, rot
import paint as shared


def turn(x=0, y=0, z=0): return rot('Z', z) @ rot('Y', y) @ rot('X', x)
def wide(x, y, z): return Matrix.Diagonal((x, y, z, 1))
def ball(b, c, r, n, col, M=Matrix()):
    """An egg: half sizes r, colours from the bottom up."""
    r = (r,) * 3 if not isinstance(r, tuple) else r; m = max(4, n // 2 + 1); b.lathe([(max(.001, sin(pi * i / m)), -cos(pi * i / m)) for i in range(m + 1)], n, [col[min(len(col) - 1, i * len(col) // m)] for i in range(m)] if isinstance(col, list) else col, at(*c) @ M @ wide(*r), True, (False, False))


def make(name, bones, parts):
    """bones: name, parent, head, tail. parts: bone and Batch. Gives back the skeleton."""
    a = bpy.data.armatures.new(name); rig = bpy.data.objects.new(name, a); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in bones: e = a.edit_bones.new(n); e.head, e.tail, e.roll = h, t, 0; e.parent = a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); whole = Batch(); hang = []
    for bone, b in parts: k = len(whole.v); whole.v += b.v; whole.f += [tuple(k + i for i in f) for f in b.f]; whole.c += b.c; whole.sm += b.sm; hang += [bone] * len(b.v)
    me = whole.save(name + '_Mesh', bpy.data.materials.get('Ski pieces') or shared.material()); shared.dress(me); o = bpy.data.objects.new(name + '_Mesh', me); bpy.context.scene.collection.objects.link(o)
    for n in dict.fromkeys(hang): o.vertex_groups.new(name=n).add([i for i, h in enumerate(hang) if h == n], 1, 'REPLACE')
    o.parent = rig; o.modifiers.new('rig', 'ARMATURE').object = rig; [setattr(p, 'rotation_mode', 'QUATERNION') for p in rig.pose.bones]; print(name, sum(len(p.vertices) - 2 for p in me.polygons), 'triangles', [round(x, 2) for x in o.dimensions]); return rig


def clip(rig, name, frames, pose, every=2):
    """pose(t) gives {bone: (turn around its head, move, size)} for t from 0 to 1. Turn and move are in the world's axes."""
    act = bpy.data.actions.new(f'{rig.name}|{name}'); rig.animation_data_create().action = act
    for f in range(0, frames + 1, every):
        P = pose(f / frames)
        for b in rig.pose.bones:
            q, m, s = (*P.get(b.name, ()), *(Matrix(), (0, 0, 0), (1, 1, 1))[len(P.get(b.name, ())):]); r = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = (r.inverted() @ q.to_3x3() @ r).to_quaternion(); b.location = r.inverted() @ V(m); b.scale = s
            for k in ('rotation_quaternion', 'location', 'scale'): b.keyframe_insert(k, frame=f + 1)
    slot = rig.animation_data.action_slot or act.slots[0]; rig.animation_data.action = None; t = rig.animation_data.nla_tracks.new(); t.name = name; s = t.strips.new(name, 1, act); s.name = name; s.action_slot = slot; t.mute = True


def photo(blend, out, places, frame, camera, to, lens=50, size=(1300, 560)):
    """places: piece, x, y, z, turn. Every piece plays its first clip."""
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.max_bounces = 3; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = size; s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; s.world = w; sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.4; sun.rotation_euler = (.75, .2, .6); s.collection.objects.link(sun)
    b = Batch(); b.box((0, 0, -.05), (900, 900, .1), 'c6d6ee'); g = bpy.data.materials.new('g'); g.use_nodes = True; v = g.node_tree.nodes.new('ShaderNodeVertexColor'); g.node_tree.links.new(v.outputs[0], g.node_tree.nodes['Principled BSDF'].inputs[0]); s.collection.objects.link(bpy.data.objects.new('stage', b.save('stage', g)))
    for n, x, y, z, a in places: r = bpy.data.objects[n]; r.location = x, y, z; r.rotation_euler.z = radians(a); r.animation_data.nla_tracks[0].mute = False
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = lens; cam.data.clip_end = 2000; cam.location = camera; cam.rotation_euler = (V(to) - V(camera)).to_track_quat('-Z', 'Y').to_euler(); s.frame_set(frame); s.render.filepath = str(out); bpy.ops.render.render(write_still=True)
