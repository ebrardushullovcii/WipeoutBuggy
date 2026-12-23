# A quick look: view.py -- <out.png> <width px> <samples> <map> <row height m> <column width m> <thing[+thing]:clip:frame:az:el[:zoom:x:y:z]> ...
# thing = seller, hat, hatfree, sign, b1 to b8, all (him with hat, sign and balloons), n3 (him with the last 3 balloons), pop1, a digit for the distance, or a surfer's look
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read());exec(open(SRC+'/seller.py').read())
if os.path.exists(SRC+'/moves.py'):exec(open(SRC+'/moves.py').read())
OUT,PX,SPP,WH,RH,CW=ARGS[0],int(ARGS[1]),int(ARGS[2]),ARGS[3],float(ARGS[4]),float(ARGS[5]);S=start(WH);MK={};out=[];L=ARGS[6:]
def thing(k,d):
 if (k,d) not in MK:
  MK[k,d]=seller(d,WH) if k=='seller' else hat(d,WH) if k=='hat' else hat(d,WH,'board','seller-hat-loose') if k=='hatfree' else sign(d,WH) if k=='sign' else balloon(d,int(k[1]),WH) if k[0]=='b' and k[1:].isdigit() else popped(int(k[3]),d) if k[:3]=='pop' else D.objects['surfer-%s_LOD%d'%(k,d)];print('RESULT',k,d,tris(MK[k,d]))
 return MK[k,d]
def play(c,f):
 if c in globals().get('MOVES',{}):MOVES[c][1](ARM,f)
 else:
  for p in ARM.pose.bones:p.matrix_basis=I4.copy()
  ARM.animation_data.use_nla=False
  if c=='rest':ARM.animation_data.action=None
  else:a=D.actions[c];ARM.animation_data.action=a;ARM.animation_data.action_slot=a.slots[0];S.frame_set(f)
 bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def spread(k):return ['seller','hat','sign']+['b%d'%i for i in range(9-int(k[1:]) if k!='all' else 1,9)] if k=='all' or (k[0]=='n' and k[1:].isdigit()) else [k]
for i,q in enumerate(L):
 q=q.split(':');ks=q[0].split('+');dd=int(ks.pop()) if ks[-1].isdigit() else 0;ks=[x for k in ks for x in spread(k)]
 obs=[thing(k,dd) for k in ks];z=float(q[5]) if len(q)>5 else 1;t=V([float(x) for x in q[6:9]]) if len(q)>8 else V((0,0,RH/2))
 for o in obs:o.hide_viewport=False;o.hide_set(False)
 if 'moves_ready' in globals():moves_ready()
 dg=play(q[1],int(q[2]))
 for o in obs:m=D.meshes.new_from_object(o.evaluated_get(dg));m.transform(T((i*CW,0,0),(float(q[4]),0,0))@T(r=(0,0,-float(q[3])))@Matrix.Scale(z,4)@Matrix.Translation(-t));out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio();S.cycles.samples=SPP;S.cycles.max_bounces=3
for m in out:COL.objects.link(D.objects.new('v',m))
c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(len(L)*CW,RH);o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.location=((len(L)-1)*CW/2,-60,0);o.rotation_euler=(pi/2,0,0);c.clip_end=300
S.render.resolution_x=PX;S.render.resolution_y=int(PX*RH/(len(L)*CW));S.render.resolution_percentage=100;S.render.filepath=os.path.abspath(OUT);S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
