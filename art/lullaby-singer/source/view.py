# Quick looks: view.py <out> <look> <size m> <columns> item ...   item = az:el:x,y,z:distance[:clip:frame]
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/singer.py').read())
if os.path.exists(SRC+'/moves.py'):exec(open(SRC+'/moves.py').read())
NAME,WHICH,N=ARGS[0],ARGS[1],int(ARGS[3]);SZ=float(ARGS[2]);S=start(WHICH);D=bpy.data;feet_of();made={};out=[]
for i,q in enumerate([a for a in ARGS[4:] if ':' in a]):
 a=q.split(':');az,el,t,d=float(a[0]),float(a[1]),V([float(x) for x in a[2].split(',')]),int(a[3]);sz=SZ
 if d not in made:made[d]=singer(d);print('RESULT LOD',d,tris(made[d]))
 o=made[d];ARM.data.pose_position='POSE'
 for p in ARM.pose.bones:p.matrix_basis=I4.copy()
 ARM.animation_data.use_nla=False;ARM.animation_data.action=None
 if len(a)>4 and a[4]:
  if a[4] in globals().get('CLIPS',{}):CLIPS[a[4]][1](ARM,int(a[5]))
  else:x=D.actions[a[4]];ARM.animation_data.action=x;ARM.animation_data.action_slot=x.slots[0];S.frame_set(int(a[5]))
 if len(a)>6:sz=float(a[6])
 bpy.context.view_layer.update();m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(Matrix.Translation(((i%N)*1.03,0,-(i//N)*1.03))@T(r=(el,0,0))@T(r=(0,0,-az))@Matrix.Scale(1/sz,4)@Matrix.Translation(-t));bm=bmesh.new();bm.from_mesh(m);cx,cz=(i%N)*1.03,-(i//N)*1.03;bmesh.ops.delete(bm,geom=[f for f in bm.faces if max(abs(f.calc_center_median().x-cx),abs(f.calc_center_median().z-cz))>.51],context='FACES');bm.to_mesh(m);bm.free();out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio()
for m in out:COL.objects.link(D.objects.new('v',m))
R_=(len(ARGS)-5)//N+1;c=D.cameras.new('c');c.type='ORTHO';o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;c.ortho_scale=max(N,R_)*1.03;o.location=((N-1)*.515,-30,-(R_-1)*.515);o.rotation_euler=(pi/2,0,0);px=int(os.getenv('PX','1500'));S.render.resolution_x=px if N>=R_ else px*N//R_;S.render.resolution_y=px if R_>=N else px*R_//N;S.cycles.samples=int(os.getenv('SPP','16'));S.render.filepath=WORK+'/'+NAME+'.png';bpy.ops.render.render(write_still=True)
