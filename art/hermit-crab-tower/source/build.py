"""Builds every part into an empty scene. Used by save.py and by the check pictures."""
import os

import bpy

from kit import *  # noqa: F401,F403

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.context.scene.unit_settings.system = 'METRIC'
materials()
start()
for f in ('crab', 'ladder', 'moving', 'loose'):
    if os.path.exists('%s/%s.py' % (HERE, f)): exec(compile(open('%s/%s.py' % (HERE, f), encoding='utf8').read(), f + '.py', 'exec'))
bpy.context.view_layer.update()
