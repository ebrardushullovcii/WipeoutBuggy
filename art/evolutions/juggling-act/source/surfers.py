"""Surfer clips for the evolutions, on the shared 20-bone skeleton, so all six looks can play them.

python surfers.py          -> surfer-juggled.blend and .glb: Surfer_Juggled and Surfer_Thrown. The surfer in the file is only there to look at.
The other two evolutions run save() from here with their own clips.
"""
import os

if 'HOME' not in globals():
    HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(HOME, '..', 'juggling-act', 'source', 'kit.py'), encoding='utf8').read())

poses = {'__file__': os.path.join(MORE, 'surfers.py'), '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']


def save(name, clips):
    """clips: {clip name: (frames of the loop, function(armature, frame))}"""
    bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    arm.animation_data_clear()
    kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
    for o in list(bpy.data.objects):
        if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    s = bpy.context.scene
    s.render.fps = 24
    for n, (frames, fn) in clips.items():
        clip(arm, n, frames + 1, lambda f: fn(arm, f), 1)
    rest(arm)
    for a in bpy.data.actions: a.use_fake_user = True
    s.world = s.world or bpy.data.worlds.new('World')
    for t in arm.animation_data.nla_tracks: t.mute = False
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True); kip.select_set(True)
    bpy.ops.export_scene.gltf(filepath=HOME + '/%s.glb' % name, export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
    for i, t in enumerate(arm.animation_data.nla_tracks): t.mute = i > 0
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    tidy = {'__name__': 'tidy', '__file__': 'x'}
    exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
    tidy['tidy_save'](HOME + '/%s.blend' % name)
    print('OUT saved', name, sorted(clips))


def juggled(arm, f):
    """A star: arms and legs out, going round and having the time of his life. Root in the middle of the body."""
    a = tau * (f - 1) / 24; s, c = sin(a), cos(a)
    pose(arm, (6 * s, 0, 5 * c), (0, 0, -.80), (-6 + 4 * s, 5 * c, 0), (-8, 6 * c, 0), (-6 + 6 * s, -7 * c, 8 * s),
         ua=((-.86, -.12 + .10 * s, .48 + .16 * c), (.86, -.12 - .10 * s, .48 - .16 * c)), fa=((-.62, -.22 + .2 * s, .74 + .2 * c), (.62, -.22 - .2 * s, .74 - .2 * c)),
         th=((-.66, -.12 + .12 * c, -.74), (.66, -.12 - .12 * c, -.74)), ca=((-.52, .18 - .16 * s, -.82), (.52, .18 + .16 * s, -.82)), foot=((8, 0, -18), (8, 0, 18)))


def thrown(arm, f):
    """Head first like a superhero, one fist out, legs fluttering. Flies towards -Y, root in the middle of the body."""
    a = tau * (f - 1) / 12; s = sin(a)
    pose(arm, (84 + 3 * s, 5 * s, 0), (0, .80, 0), (-6, 0, 0), (-10, 0, 3 * s), (-52, 0, 5 * s),
         ua=((-.26, -.10, .96), (.62, .20, -.72)), fa=((-.02, -.10, 1), (.10, -.34, -.90)), th=((-.24, .22 * s, -.95), (.24, -.22 * s, -.95)), ca=((-.18, .16 + .26 * s, -.95), (.18, .16 - .26 * s, -.95)), foot=((52, 0, 0), (52, 0, 0)))


if __name__ == '__main__' and os.path.basename(HOME) == 'juggling-act':
    save('surfer-juggled', {'Surfer_Juggled': (24, juggled), 'Surfer_Thrown': (12, thrown)})
