# A quick look: view.py <out.png> <width px> <samples> <map> <row height m> <column width m> <thing[+thing]:clip:frame:az:el[:zoom:x:y:z]> ...   thing = mum, stuff, holds-pot, holds-wings, wears, gear-pot, gear-wings, or a surfer's look. All in one row
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read());exec(open(SRC+'/mum.py').read())
if os.path.exists(SRC+'/moves.py'):exec(open(SRC+'/moves.py').read())
OUT,PX,SPP,WH,RH,CW=ARGS[0],int(ARGS[1]),int(ARGS[2]),ARGS[3],float(ARGS[4]),float(ARGS[5]);S=start(WH);MK={};out=[];L=ARGS[6:]
def other(k,d):
 # a surfer of this map's crowd
 n='surfer-%s_LOD%d'%(k,d)
 if WH=='coast':return D.objects[n]
 with D.libraries.load(ART+'/'+CROWDS[WH]) as (a,b):b.objects=[n]
 o=b.objects[0];COL.objects.link(o);o.parent=ARM
 for q in o.modifiers:q.object=ARM
 return o
def thing(k,d):
 if (k,d) not in MK:
  MK[k,d]=mum(d,WH) if k=='mum' else stuff(d,WH) if k=='stuff' else wears(d,WH) if k=='wears' else holds(k[6:],d,WH) if k.startswith('holds') else gear(k[5:],d,WH) if k.startswith('gear') else other(k,d)
  if k not in('kip','coco','finn','luna','bo','june'):print('RESULT',k,d,tris(MK[k,d]))
 return MK[k,d]
def play(c,f):
 if c in globals().get('MOVES',{}):MOVES[c][1](ARM,f)
 else:
  for p in ARM.pose.bones:p.matrix_basis=I4.copy()
  ARM.animation_data.use_nla=False
  if c=='rest':ARM.animation_data.action=None
  else:a=D.actions[c];ARM.animation_data.action=a;ARM.animation_data.action_slot=a.slots[0];S.frame_set(f)
 bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
for i,q in enumerate(L):
 q=q.split(':');ks=q[0].split('+');dd=0
 if ks[-1].isdigit():dd=int(ks.pop())
 obs=[thing(k,dd) for k in ks];z=float(q[5]) if len(q)>5 else 1;t=V([float(x) for x in q[6:9]]) if len(q)>8 else V((0,0,RH/2))
 for o in obs:o.hide_viewport=False;o.hide_set(False)
 if 'moves_ready' in globals():moves_ready()
 dg=play(q[1],int(q[2]))
 for o in obs:m=D.meshes.new_from_object(o.evaluated_get(dg));m.transform(T((i*CW,0,0),(float(q[4]),0,0))@T(r=(0,0,-float(q[3])))@Matrix.Scale(z,4)@Matrix.Translation(-t));out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio();S.cycles.samples=SPP;S.cycles.max_bounces=3
for m in out:COL.objects.link(D.objects.new('v',m))
c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=len(L)*CW if len(L)*CW>RH else RH;o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.location=((len(L)-1)*CW/2,-60,0);o.rotation_euler=(pi/2,0,0);c.clip_end=300
S.render.resolution_x=PX;S.render.resolution_y=int(PX*RH/(len(L)*CW));S.render.resolution_percentage=100;S.render.filepath=os.path.abspath(OUT);S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
