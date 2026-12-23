import bpy,os
from pathlib import Path
s=bpy.context.scene
s.render.resolution_percentage=int(os.environ.get('PCT','100'))
for o in sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name):
 if os.getenv('VIEWS') and o.name not in os.environ['VIEWS'].split(','):continue
 s.camera=o
 s.render.resolution_x,s.render.resolution_y=(1722,1290) if o.name=='plan' else (1080,608)
 s.render.filepath=str(Path(os.getenv('OUT','renders'),o.name+'.png').resolve())
 bpy.ops.render.render(write_still=True)
