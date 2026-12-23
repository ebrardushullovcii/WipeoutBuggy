# blender -b --factory-startup -P extract.py : pull the approved enamel atlas out of the water cannon (read only)
import bpy,os
S=os.path.dirname(os.path.abspath(__file__));os.makedirs(S+'/work',exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(S+'/../../water-cannon/water-cannon.blend'))
for i in bpy.data.images:
    if i.packed_file: open(S+'/work/ref_'+i.name.split('.')[0]+'.png','wb').write(i.packed_file.data)
