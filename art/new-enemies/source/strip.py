# Clip strips: strip.py <out> <who> <az> <el> <columns> <step width> clip:frame,frame,... [clip:...]   one row per clip. who = rubber, leader, a look
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/people.py').read());exec(open(SRC+'/moves.py').read())
NAME,WHO,AZ,EL,W_=ARGS[0],ARGS[1],float(ARGS[2]),float(ARGS[3]),float(ARGS[5]);D=bpy.data;S=start();FEET=D.objects['surfer-kip_LOD3' if WHO not in('rubber','leader') else 'surfer-luna_LOD3'];FEET.hide_viewport=False;FEET.hide_set(False)
# the light body without its board measures the ground
bm=bmesh.new();bm.from_mesh(FEET.data);dl=bm.verts.layers.deform.active;gb=FEET.vertex_groups['board'].index;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gb,0)>.5],context='VERTS');bm.to_mesh(FEET.data);bm.free()
ob=rubber(0) if WHO=='rubber' else leader(0) if WHO=='leader' else D.objects['surfer-%s_LOD0'%WHO];ob.hide_viewport=False;ob.hide_set(False);ob.hide_render=False;T_={**CHAIN,**RUBBER,**LEADER};out=[];rows=ARGS[6:]
for r,q in enumerate(rows):
 c,fr=q.split(':')
 for i,f in enumerate(fr.split(',')):
  k,fn=T_[c];FEET.hide_set(False);fn(ARM,int(f));m=D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(T((i*W_,0,-r*2.75),(EL,0,0))@T(r=(0,0,-AZ)));out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio()
for m in out:COL.objects.link(D.objects.new('v',m))
n=int(ARGS[4]);c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=n*W_;o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.location=((n-1)*W_/2,-60,1.18-(len(rows)-1)*1.375);o.rotation_euler=(pi/2,0,0);c.clip_end=300;S.render.resolution_x=1800;S.render.resolution_y=int(1800*2.75*len(rows)/(n*W_));bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_%s.blend'%NAME,compress=False)
