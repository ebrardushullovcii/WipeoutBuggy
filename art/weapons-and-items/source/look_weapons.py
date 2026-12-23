import os;D=os.path.dirname(os.path.abspath(__file__))
exec(open(D+'/weapons.py').read());exec(open(D+'/sheet.py').read().split('\n',2)[2])
begin();W=build_weapons();studio(int(os.getenv('PX','900')),int(os.getenv('PX','900'))*2//3,10)
for c in bpy.data.collections:
 for o in c.objects:
  if o.type=='MESH':print('TRI',c.name,o.name,tris(o))
bpy.context.scene.frame_set(4)
V_={'bite':((9.6,-4.4,2.0),(6.6,-1.1,.7),42),'duck':((17.5,-2.6,1.1),(16.55,0,.42),50),'coco':((13.8,-2.2,1.2),(13.05,0,.35),50),'pump':((10.9,-3.7,1.4),(10,-1.0,.45),45),'taps':((3.6,-3.4,2.2),(1.6,0,1.0),50),'wave':((2,-10,5),(0,-.4,.8),40),'waveback':((0,10.5,5),(0,0,.8),40),'shark':((9.4,-4.4,2.1),(6.9,-.3,.35),45),'trio':((12.6,-7,3.2),(11.5,-.7,.5),42),'duo':((19.6,-7,3.2),(18.2,-.7,.5),42)}
for k in os.getenv('V','wave waveback shark trio duo').split():
 if k=='bite':
  r=bpy.data.objects['Shark'];[setattr(t,'mute',t.name!='Shark_Bite') for t in r.animation_data.nla_tracks];bpy.context.scene.frame_set(11)
 cam(*V_[k]);shot('w_'+k)
