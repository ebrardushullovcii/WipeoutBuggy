"""The picture helpers of ../../crowd/source/stage.py, for the airport file."""
import layout, sys
import stage
from stage import *
ROOT = os.path.dirname(layout.HERE); LOOKS = layout.LOOKS
def load(file='surfer-airport.blend', root=None):
    """Bring a crowd into the open scene, hidden. Returns the skeleton and {(look, lod): object}."""
    with bpy.data.libraries.load(os.path.join(root or ROOT, file)) as (x, y): y.objects = x.objects; y.actions = x.actions
    c = bpy.data.collections.new('crowd source'); bpy.context.scene.collection.children.link(c)
    for o in y.objects: c.objects.link(o); o.hide_set(False); o.hide_render = True
    arm = next(o for o in y.objects if o.type == 'ARMATURE'); return arm, {(k, i): next(o for o in y.objects if o.name.startswith('surfer-%s_LOD%d' % (k, i))) for k in LOOKS for i in range(4)}
