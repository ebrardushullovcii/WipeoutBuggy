import bpy,os,time
from pathlib import Path
from mathutils import Vector
import ctypes
def wait_for_memory():
 if os.name!='nt':return
 while True:
  mem=(ctypes.c_uint64*8)();mem[0]=64
  ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
  if mem[2]>2*1024**3:break
  print('Waiting for RAM',mem[2]//1048576,flush=True);time.sleep(12)
wait_for_memory()
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.getenv('TRACK','race-coast.blend')))
s=bpy.context.scene
pref=bpy.context.preferences.addons['cycles'].preferences
dev=os.getenv('DEVICE','OPTIX')
if dev!='CPU':
 pref.compute_device_type=dev;pref.get_devices()
 for device in pref.devices:device.use=device.type==dev
 s.cycles.device='GPU'
s.cycles.device='CPU' if dev=='CPU' else 'GPU'
s.render.resolution_percentage=int(os.getenv('PCT','100'))
s.cycles.samples=int(os.getenv('SPP','16'))
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=False
s.render.threads_mode='FIXED';s.render.threads=3
dest=Path(os.getenv('OUT','renders'))
dest.mkdir(exist_ok=True)
for name in os.getenv('VIEWS','start,jump,chaos,shortcut,finish,overview').split(','):
 wait_for_memory()
 if name.startswith('drive-'):
  import sys
  sys.path.insert(0,str(Path('source').resolve()))
  from route import line
  d,h,target= {'festival':(22,6,2.6),'pier':(100,8.5,1.1),'flume':(1214,24,1.4),'falls':(356,13.91,3.85),'drop':(638,18,.9),'canyon':(1633,32.96,3.6),'wash':(986,21.9,3.7)}[name[6:]]
  x,y,t=line(d)
  from math import cos,sin
  cam=bpy.data.objects['lip']
  cam.location=(x,y,h+3)
  cam.rotation_euler=Vector((23*cos(t),23*sin(t),target-3)).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=21
  s.camera=cam
 else:
  s.camera=cam=bpy.data.objects[name]
 s.frame_set(28 if name=='chaos' else 1)
 top=name=='overview'
 s.world.mist_settings.start=1450 if top else 18
 s.world.mist_settings.depth=5600 if top else 245
 for c in s.collection.children:
  if c.name.startswith('11 '):c.hide_render=top or bool(os.getenv('DRIVE'))
  if c.name.startswith(('04 ','05 ','06 ','07 ','08 ','11 ','12 ')):
   for o in c.objects:
    if o.name.startswith('Trade clouds'):o.hide_render=top
    elif o.location.length>0:
     dist=(o.location-cam.location).length
     o.hide_render=not top and dist>(105 if c.name.startswith(('06 ','11 ')) else 328 if c.name.startswith(('05 ','08 ')) else 575)
 s.render.filepath=str((dest/(name+'.png')).resolve())
 print('SHOT',name,flush=True)
 bpy.ops.render.render(write_still=True)
