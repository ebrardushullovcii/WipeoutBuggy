import os;D=os.path.dirname(os.path.abspath(__file__))
exec(open(D+'/items.py').read());exec(open(D+'/sheet.py').read().split('\n',2)[2])
begin();W=build_items();studio(720,540,8)
for c in bpy.data.collections:
 for o in c.objects:
  if o.type=='MESH':print('TRI',c.name,o.name,tris(o))
sc=bpy.context.scene;sc.frame_set(4)
def track(rig,n,f):
 r=bpy.data.objects[rig]
 for t in r.animation_data.nla_tracks:t.mute=t.name!=n
 sc.frame_set(f)
V_={'xp':((1.6,-3.6,1.5),(.75,0,.6),40),'loot':((5.6,-4.4,2.3),(4,0,.75),45),'open':((5.6,-6.2,2.8),(4,0,1.4),40),'box':((8.6,-4,1.7),(7.4,0,.9),45),'race':((11.6,-3.6,1.7),(10.7,0,.4),45),'mini':((14.8,-4,1.9),(13.8,0,.7),42),'gull':((18.3,-3.6,1.9),(16.8,-.1,1.1),42),'gullback':((16.2,4.4,2.9),(16.8,0,1.1),42)}
for k in os.getenv('V',' '.join(V_)).split():
 if k=='open':track('LootBox_Rig','Loot_Open',61)
 cam(*V_[k]);shot('i_'+k)
