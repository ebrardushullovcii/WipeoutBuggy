"""What a hug does to a surfer: one clip on the skeleton of the crowd, so all six looks can play it.

python surfers.py                      -> ../surfer-hugged.blend and .glb. The surfer in the file is only there to look at
python surfers.py look out.png 1,7,13  -> a check picture together with the snowman

Surfer_Hugged, 24 frames, loops. The surfer's origin is the snowman's origin, turned half a circle: they look at each other. The clip lifts him off the ground and in front of the belly."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART = os.path.normpath(HOME + '/../..'); sys.dont_write_bytecode = True
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}; args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses); sys.argv = args
import bpy
from math import cos, pi, radians, sin, tau
from mathutils import Matrix, Vector as V

def hugged(arm, f):
    """squeezed so hard that his feet leave the ground. Arms trapped, cheek in the snow, legs still running"""
    a = tau * (f - 1) / 24; s, c = sin(a), cos(a); b = sin(2 * a)
    poses['pose'](arm, (5 + 2 * b, 5 * s, 0), (0, 1.17, .56 + .03 * b), (-5, 0, 3 * s), (-8, 0, 4 * s), (-26 + 4 * b, 10 + 5 * s, 38 + 6 * s),
        ua=((-.66, -.16, -.72 + .06 * s), (.66, -.16, -.72 - .06 * s)), fa=((-.52, -.10 + .10 * b, .78 + .25 * s), (.52, -.10 - .10 * b, .78 - .25 * s)),
        th=((-.26, -.42 * s + .05, -.88), (.26, .42 * s + .05, -.88)), ca=((-.10, .55 - .40 * c, -.75), (.10, .55 + .40 * c, -.75)), foot=((28 + 14 * c, 0, -10), (28 - 14 * c, 0, 10)))
    p = arm.pose.bones.get('board')
    if p: p.scale = (.001,) * 3; p.location = p.bone.matrix_local.to_3x3().transposed() @ V((0, 1.2, .4))          # no room for a surfboard in a hug


def load():
    bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False); arm = bpy.data.objects['surfer-crowd']; kip = bpy.data.objects['surfer-%s_LOD0' % os.getenv('LOOK', 'kip')]; kip.hide_viewport = kip.hide_render = False; arm.animation_data_clear()
    for o in list(bpy.data.objects):
        if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bpy.context.scene.render.fps = 30; return arm, kip


if __name__ == '__main__':
    arm, kip = load()
    if sys.argv[1:2] == ['look']:
        sys.path.insert(0, HERE); import kit, look, snowman; from PIL import Image
        kit.materials(); rig, looks = snowman.meshes(); look.stage(8); arm.rotation_euler.z = pi; arm.rotation_mode = 'XYZ'; got = []; views = [float(q) for q in (sys.argv[4] if len(sys.argv) > 4 else '-60,30').split(',')]
        for o in looks[1:]: o.hide_render = True
        for f in [int(q) for q in sys.argv[3].split(',')]:
            snowman.put(rig, snowman.hug(16 + f % 20)); hugged(arm, f)
            for az in views: look.shoot('work/_h.png', [az, 8, 4.8, 0, -.7, 1.6], 520); got.append(Image.open('work/_h.png').convert('RGB'))
        n = min(4, len(got)); s = Image.new('RGB', (520 * n, 520 * -(-len(got) // n))); [s.paste(g, (i % n * 520, i // n * 520)) for i, g in enumerate(got)]; s.save(sys.argv[2]); print('OUT'); raise SystemExit
    poses['clip'](arm, 'Surfer_Hugged', 25, lambda f: hugged(arm, f), 1); poses['rest'](arm)
    for a in bpy.data.actions: a.use_fake_user = True
    for i in bpy.data.images:                                 # a small copy of the crowd's picture will do
        if i.size[0] > 1024: i.scale(1024, 1024); i.pack()
    bpy.ops.object.select_all(action='DESELECT'); kip.name = kip.data.name = 'Kip'; arm.hide_viewport = False; arm.select_set(True); kip.select_set(True); bpy.context.view_layer.objects.active = arm
    for t in arm.animation_data.nla_tracks: t.mute = False
    bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-hugged.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO'); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
    tidy = {'__name__': 'tidy', '__file__': 'x'}; exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy); tidy['tidy_save'](HOME + '/surfer-hugged.blend'); print('OUT saved surfer-hugged')
