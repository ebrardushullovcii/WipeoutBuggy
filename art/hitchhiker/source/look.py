# look.py <out> <map> <columns> view ...   view = distance:clip:frame:azimuth:elevation:x,y,z:size    puts views side by side and draws them
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read())
NAME,MAP,N=ARGS[0],ARGS[1],int(ARGS[2]);PX=int(os.getenv('PX','700'));SPP=int(os.getenv('SPP','16'));exec(open(SRC+'/people_hitch.py').read());D=bpy.data;S=start(MAP);[setattr(o,'hide_render',True) for o in D.objects];FEET=light()
if os.path.exists(SRC+'/moves.py'):exec(open(SRC+'/moves.py').read())
made={};out=[]
for i,q in enumerate(ARGS[3:]):
 d,c,f,az,el,t,sz=q.split(':');d=int(d);f=int(f)
 if d not in made:made[d]=hitchhiker(d);print('RESULT',MAP,d,tris(made[d]),[round(x,2) for x in made[d].dimensions])
 o=made[d];ARM.animation_data.use_nla=False;ARM.animation_data.action=None;[setattr(p,'matrix_basis',I4.copy()) for p in ARM.pose.bones]
 if c in globals().get('HITCH',{}):HITCH[c][1](ARM,f)
 elif c!='rest':base(ARM,c,f)
 upd();m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(Matrix.Translation(((i%N)*1.03,0,-(i//N)*1.03))@T(r=(float(el),0,0))@T(r=(0,0,-float(az)))@Matrix.Scale(1/float(sz),4)@Matrix.Translation(-V([float(x) for x in t.split(',')])));out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio();[COL.objects.link(D.objects.new('v',m)) for m in out]
n=(len(ARGS)-4)//N+1;c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(N,n)*1.03;o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.location=((N-1)*.515,-30,-(n-1)*.515);o.rotation_euler=(pi/2,0,0);c.clip_end=200
S.render.resolution_x,S.render.resolution_y=N*PX,n*PX;S.render.resolution_percentage=100;c.ortho_scale=1.03*max(N,n);S.render.film_transparent=False;S.world.node_tree.nodes['Background'].inputs[1].default_value=.7;S.cycles.samples=SPP;S.cycles.max_bounces=3;S.render.threads_mode='FIXED';S.render.threads=4;S.render.image_settings.file_format='PNG';S.render.filepath=WORK+'/%s.png'%NAME;bpy.ops.render.render(write_still=True)
