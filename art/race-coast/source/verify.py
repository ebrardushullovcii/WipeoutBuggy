"""Reopen both deliverables from disk. Run in Blender from race-coast."""
import bpy,os
from pathlib import Path
for file in ['race-coast.blend','kit.blend']:
 assert Path(file).stat().st_size<100000000
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(file))
 s=bpy.context.scene;data=bpy.data
 print(file,'objects',len(s.objects),'images',len([i for i in data.images if i.source=='FILE']))
 assert not any(i.source=='FILE' and not i.packed_file for i in data.images)
 assert not any(o.library or (o.data and o.data.library) for o in data.objects)
 if file.startswith('kit'):
  assert len(s.objects)==18 and all(o.asset_data for o in s.objects)
  continue
 assert s.frame_current==1 and s.camera.name=='start'
 assert all(s.objects[tag].type=='CAMERA' for tag in ['overview','start','jump','chaos','shortcut','finish'])
 for prefix,count in [('Grid ',8),('CP ',16),('Item ',44),('Reset ',36),('DROP ',3),('Pivot ',3),('Release ',3)]:
  objs=[o for o in s.objects if o.name.startswith(prefix)]
  print(prefix,len(objs))
  assert len(objs)==count
 for o in s.objects:
  for key in ['target','trigger_target']:
   if key in o:assert o[key] in s.objects
 print('Packed files, markers and links OK')
