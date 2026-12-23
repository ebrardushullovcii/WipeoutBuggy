# Strips of a clip: strip.py -- <look> <az> <el> <columns> <step m> clip:frame,frame,... [clip:...]   one row per clip, into work/strip_<first clip>.png
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/singer.py').read());exec(open(SRC+'/moves.py').read())
S=start(ARGS[0]);D=bpy.data;AZ,EL,n,W_=float(ARGS[1]),float(ARGS[2]),int(ARGS[3]),float(ARGS[4]);feet_of();ob=singer(int(os.getenv('LOD','1')));out=[];rows=ARGS[5:];ARM.animation_data.use_nla=False;ARM.animation_data.action=None;H_=float(os.getenv('H','4.7'))
for r,q in enumerate(rows):
 c,fr=q.split(':')
 for i,f in enumerate(fr.split(',')):
  if c in('Sing_Down',) and int(f)>21:CLIPS[c][1](ARM,20)
  CLIPS[c][1](ARM,int(f));upd();m=D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(T((i*W_,0,-r*H_),(EL,0,0))@T(r=(0,0,-AZ)));out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio()
for m in out:COL.objects.link(D.objects.new('v',m))
# a thin ground line under each row
for r in range(len(rows)):g=B();g.box((n*W_,.02,.008),'dark' if 'dark' in REG else 'brow',0,T(((n-1)*W_/2,3,-r*H_)));g.make('line')
c=D.cameras.new('c');c.type='ORTHO';o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;w,h=n*W_,len(rows)*H_;c.ortho_scale=max(w,h);px=int(os.getenv('PX','1500'));S.render.resolution_x=px if w>=h else int(px*w/h);S.render.resolution_y=px if h>w else int(px*h/w);o.location=((n-1)*W_/2,-60,float(os.getenv('Z0','2.15'))-(len(rows)-1)*H_/2);o.rotation_euler=(pi/2,0,0);c.clip_end=300;S.cycles.samples=8;S.render.filepath=WORK+'/strip_%s.png'%rows[0].split(':')[0];bpy.ops.render.render(write_still=True)
