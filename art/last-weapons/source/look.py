# Quick looks, all views in one picture: look.py <weapon> columns level@root:clip:frame:az:el:x,y,z:size ...   puts them side by side into work/scene_look_<weapon>.blend, draft.py draws it
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/%s.py'%ARGS[0]).read());begin();build();studio();print('RESULT tris',{o.name:tris(o) for o in bpy.data.objects if o.type=='MESH'})
N=int(ARGS[1]);S_=bpy.context.scene;out=[]
for i,q in enumerate(ARGS[2:]):
 r,c,f,az,el,t,sz=q.split(':');lv,r=r.split('@') if '@' in r else (1,r);globals().get('level',lambda n:0)(int(lv));roots=[bpy.data.objects[k] for k in r.split('+')];play(c);S_.frame_set(int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 M=Matrix.Translation(((i%N)*1.05,0,-(i//N)*1.18))@T(r=(float(el),0,0))@T(r=(0,0,-float(az)))@Matrix.Scale(1/float(sz),4)@Matrix.Translation(-V([float(x) for x in t.split(',')]))
 for r_ in roots:
  R0=Matrix.Translation(-r_.matrix_world.translation) if r_.parent is None else I4
  for o in (r_,*r_.children_recursive):
   if o.type=='MESH' and not o.hide_render:e_=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e_);m.transform(M@R0@e_.matrix_world);out.append((o.name,m))
for o in list(bpy.data.objects):
 if o.type in('MESH','EMPTY','ARMATURE'):bpy.data.objects.remove(o)
for n,m in out:S_.collection.objects.link(bpy.data.objects.new('v '+n,m))
R_=(len(ARGS)-3)//N+1;c=bpy.data.cameras.new('look');c.type='ORTHO';c.ortho_scale=max(N*1.05,.01);o=bpy.data.objects.new('look',c);S_.collection.objects.link(o);S_.camera=o;o.location=((N-1)*.525,-30,-(R_-1)*.59);o.rotation_euler=(pi/2,0,0);c.clip_end=200
S_.render.resolution_x=2000;S_.render.resolution_y=int(2000*R_*1.18/(N*1.05));bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_look_%s.blend'%ARGS[0],compress=False)
