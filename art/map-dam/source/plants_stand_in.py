"""Saves the stand-in plants in a row, each once, for whoever makes art/plants-dam.
SHAPES=1 SAVE=work/shapes.blend blender -b work/base.blend --python-exit-code 1 -P source/look.py, then blender -b work/shapes.blend --python-exit-code 1 -P source/plants_stand_in.py"""
import bpy
from pathlib import Path
kinds=('MapleRed','MapleGold','Birch','Fir','Reed','Tuft','Fern','Moss');keep=sorted((m for m in bpy.data.meshes if m.name.endswith('_LOD0') and m.name.split('_')[0] in kinds),key=lambda m:(kinds.index(m.name.split('_')[0]),m.name));old=bpy.context.scene
s=bpy.data.scenes.new('Dam plants • stand-ins');s.unit_settings.system='METRIC';x=0
for m in keep:o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o);w=o.dimensions.x or max(v.co.x for v in m.vertices)*2;o.location.x=x+w/2;x+=w+1.5
bpy.data.libraries.write(str(Path('plants-stand-in.blend').resolve()),{s},compress=True);print('PLANTS',len(keep),[m.name for m in keep])
