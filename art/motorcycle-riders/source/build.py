"""Write riding-actions.blend: a hold and a two-second loop for each of the eight riders."""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from riders import *

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.scene.render.fps = 24
only = os.getenv('ONLY'); names = only.split(',') if only else list(RIDERS)
actions = set()
for nick in names:
    rig, _ = load(nick); pose = poser(nick, rig)
    for clip, count in (('Saddle', 1), ('Ride', 48)):
        old = bpy.data.actions.get(nick + '_' + clip); assert not old, old
        actions.add(animate(rig, nick + '_' + clip, pose, count))
bpy.data.libraries.write(os.getenv('OUT') or os.path.join(HERE, 'riding-actions.blend'), actions, fake_user=True, compress=True)
print('wrote', sorted(a.name for a in actions))
