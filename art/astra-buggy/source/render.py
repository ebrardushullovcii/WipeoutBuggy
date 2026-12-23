import bpy,os
from math import atan2
s=bpy.context.scene
s.cycles.samples=int(os.getenv('SPP','12'));s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045
s.render.resolution_percentage=int(os.getenv('SIZE','100'))
cams={o.name:o for o in bpy.data.objects if o.type=='CAMERA'}
stage=bpy.data.objects['Shoreline • turntable']
for name in os.getenv('VIEWS','hero rear detail side').split():
 cam=cams[name];s.camera=cam;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=cam.location.xy.length-(.65 if name!='detail' else 1.56);cam.data.dof.aperture_fstop=1.38 if name!='detail' else 4.4
 stage.rotation_euler.z=atan2(cam.location.x,-cam.location.y)
 s.render.filepath=os.path.abspath('renders/'+name+'.png')
 bpy.ops.render.render(write_still=True)
