"""Looks at the finished geese, posed by their own clips: view.py -- out.png <width> <turn> <height> <middle z> <place>:<clip>:<frame>[:<distance>] ...
place: desert, dam or coast. Faces seen from behind are pink, because the game doesn't draw them; SHOW=plain in the environment leaves them as they are."""
import bpy, os, sys
from math import *
from mathutils import Vector as V, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); COAST = os.path.join(ROOT, '..', 'more-enemies', 'car-hunter.blend'); FILES = {'desert': 'car-hunter-desert.blend', 'dam': 'car-hunter-dam.blend'}; CREW = {}


def goose(place, clip, frame, lod=0):
    """The goose, posed and frozen, as one mesh."""
    file = COAST if place == 'coast' and lod < 3 else os.path.join(ROOT, FILES.get(place, 'car-hunter-coast-lod3.blend')); key = (file, lod)
    if key not in CREW:
        with bpy.data.libraries.load(file) as (a, b): b.objects = ['car-hunter_LOD%d' % lod]
        with bpy.data.libraries.load(COAST if place == 'coast' else file) as (a, c): c.actions = list(a.actions); names = list(a.actions)
        ob = b.objects[0]; arm = ob.parent
        for o in (ob, arm): bpy.context.scene.collection.objects.link(o); o.hide_set(False); o.hide_viewport = False; o.hide_render = True
        CREW[key] = ob, arm, dict(zip(names, c.actions))
    ob, arm, acts = CREW[key]; k = arm.animation_data_create(); k.use_nla = False; k.action = acts[clip]; k.action_slot = acts[clip].slots[0]
    for p in arm.pose.bones: p.matrix_basis.identity()
    bpy.context.scene.frame_set(int(frame)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; wide, turn, high, mid = map(float, a[1:5]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; n = len(a) - 5
    for i, q in enumerate(a[5:]): q = q.split(':'); o = D.objects.new('v', goose(q[0], q[1], q[2], int(q[3]) if len(q) > 3 else 0)); S.collection.objects.link(o); o.matrix_world = Matrix.Translation(((i - (n - 1) / 2) * wide / n, 0, 0)) @ Matrix.Rotation(-radians(turn), 4, 'Z')
    for m in {m for o in S.objects if o.type == 'MESH' and not o.hide_render for m in o.data.materials} if 'plain' not in os.environ.get('SHOW', '') else ():
        nt = m.node_tree; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket; x = nt.nodes.new('ShaderNodeMixShader'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'], x.inputs[0]); nt.links.new(s, x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 10; S.cycles.max_bounces = 2; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.view_settings.view_transform = 'Standard'
    w = S.world = D.worlds.new('W'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; l = D.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = .1; s = D.objects.new('s', l); S.collection.objects.link(s); s.rotation_euler = (.75, .1, -.5)
    c = D.cameras.new('c'); o = D.objects.new('c', c); S.collection.objects.link(o); S.camera = o; c.lens = 85; h = radians(high); v = V((0, -cos(h), sin(h))); o.location = V((0, 0, mid)) + v * wide / (36 / 85) * 1.05; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x = 1500; S.render.resolution_y = int(1500 * min(1, 4.6 / wide)); S.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
