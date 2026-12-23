# Quick looks at the cap and the letters: sleep_view.py <out> <size> item ...  item = cap|zzz:lod:az:el:clip:frame
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sleep.py')).read())
begin_=bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.world=bpy.data.worlds.new('w');collection('sleep');a,z,C,L=sign();[print('RESULT',o.name,tris(o)) for o in C+L]
out=[];IT=ARGS[2:];N=int(os.getenv('COLS','4'));sz=float(ARGS[1])
for i,q in enumerate(IT):
 k,d,az,el,c,f=q.split(':');rig,o,cl=(a,C[int(d)],CAPCLIPS) if k=='cap' else (z,L[int(d)],ZCLIPS);rest(rig)
 if c:cl[c][1](rig,int(f))
 bpy.context.view_layer.update();m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(T((i%N,0,-(i//N)))@T(r=(float(el),0,0))@T(r=(0,0,-float(az)))@Matrix.Scale(1/sz,4)@Matrix.Translation(-V((.2,0,.9) if k=='cap' else (-.3,0,1.8))));out.append(m)
for o in list(bpy.data.objects):o.hide_render=True
studio()
for m in out:COL.objects.link(bpy.data.objects.new('v',m))
R_=(len(IT)-1)//N+1;c=bpy.data.cameras.new('c');c.type='ORTHO';o=bpy.data.objects.new('c',c);COL.objects.link(o);S.camera=o;c.ortho_scale=max(N,R_);o.location=((N-1)/2,-30,-(R_-1)/2);o.rotation_euler=(pi/2,0,0);px=int(os.getenv('PX','1400'));S.render.resolution_x=px if N>=R_ else px*N//R_;S.render.resolution_y=px if R_>=N else px*R_//N;S.cycles.samples=int(os.getenv('SPP','16'));S.render.filepath=WORK+'/'+ARGS[0]+'.png';bpy.ops.render.render(write_still=True)
