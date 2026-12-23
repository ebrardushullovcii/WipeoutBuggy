import bpy,os,math
from mathutils import Vector as V
s=bpy.context.scene
for o in list(bpy.data.collections['SUNSKIPPER 05 | Game mesh'].objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("buggy.glb"))
bpy.data.objects['Shoreline • turntable'].rotation_euler.z=math.pi
c=s.camera;c.location=(.083,9.86,4.214);c.rotation_euler=(V((0,0,1.312))-c.location).to_track_quat('-Z','Y').to_euler()
c.data.lens=44;c.data.dof.use_dof=False
s.render.resolution_x=704;s.render.resolution_y=396;s.cycles.samples=4
s.render.filepath=os.path.abspath('chase.png')
bpy.ops.render.render(write_still=True)
