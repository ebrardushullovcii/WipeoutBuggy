# ---------- wave, duck, gauge and door poses per state; collections; empties; save and export
LEVEL={0:0.,1:-2.1,2:-5.6};COLH=LV0-CZ;FULL={0:.93,1:.66,2:.2,3:0}
WAVE_YAW={0:108,1:108,2:108}
# duck sits on the shoulder of the wave, heading the way it breaks
qa=V((283,4.8));p=wpt(qa,.47);q2=wpt(V((291,5.1)),.47);t=(q2-p).normalized();n=(wpt(qa,.53)-p).normalized();up=n.cross(t);up=up if up.z>0 else -up
sd=up.cross(-t).normalized()
R3=Matrix((( -t).normalized(),sd,up)).transposed()
# keep the duck fairly upright
eul=R3.to_euler();heading=atan2(-(-t).y,-(-t).x)
dk.location=p-wav.matrix_world.translation-Z*.15;dk.rotation_euler=(0,radians(14),atan2(t.y,t.x)+pi);dk.scale=(1.2,)*3
d3.location=P(33,20.2,5.2);d3.rotation_euler=(radians(8),radians(-12),radians(33+90+180));d3.scale=(1.25,)*3
OBJ=[o for o in S.objects]
def instate(o,k):
 d=o.name.split('_')[1];return str(k) in d[1:]
def show(k,doors=1.,blink=False):
 for o in OBJ:
  v=instate(o,k) and (o is not BLINK or blink);o.hide_render=not v;o.hide_viewport=not v
 if k<3:
  colm.scale.z=(COLH+LEVEL[k])/COLH;wav.location.z=LV0+LEVEL[k];wav.rotation_euler.z=radians(WAVE_YAW[k])
 for o,s in NEED:o.rotation_euler.x=radians(s*(125-250*FULL[k]))
 for o in DOORS:
  z0=2.9 if 'Upper' in o.name else .05;o.location.z=z0+o['open_z']*doors
 bpy.context.view_layer.update()
def tris(k):return sum(TRI[o.name] for o in OBJ if o.type=='MESH' and instate(o,k) and o is not BLINK)
EMP=[]
for nm,y in(('Entry',-16),('Repair',0),('Exit',16)):
 e=bpy.data.objects.new('HT_Garage_'+nm,None);S.collection.objects.link(e);e.location=(0,y,.09);e.rotation_euler.z=pi;e.empty_display_type='SINGLE_ARROW' if 0 else 'ARROWS';e.empty_display_size=2.5;e['Use']='Vehicle origin. Local -Y is the driving direction, matching the buggy';EMP.append(e)
for o in OBJ:
 o['states']=','.join(o.name.split('_')[1][1:])
show(0)
print('STATE TRIS',[tris(k) for k in range(4)],flush=True)
if '--list' in sys.argv or 'save' in sys.argv:
 for o in OBJ:print('OBJ',o.name,TRI[o.name],[round(v,2) for v in o.dimensions],[round(v,2) for v in o.matrix_world.translation],o.parent.name if o.parent else '-',flush=True)
if 'save' in sys.argv:exec(open(SRC+'/export.py').read())
