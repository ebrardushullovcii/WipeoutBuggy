# Quick looks at the builder: view.py <place> <out> <clip:frame:turn:height:x,y,z:size:distance> ...   side by side
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read(),'base','exec'));exec(open(SRC+'/builder.py').read())
W_=ARGS[0];D=bpy.data;S=start(W_,'surfers/crowd/surfer-crowd.blend');out=[];made={}

if os.path.exists(SRC+'/moves.py'):exec(compile(open(SRC+'/moves.py').read(),'moves','exec'));setup_moves()
L=ARGS[2:]
for i,q in enumerate(L):
 c,f,az,el,t,sz,d=q.split(':');d=int(d)
 if d not in made:made[d]=builder(W_.lower(),d);print('TRIS',d,tris(made[d]))
 o=made[d]
 if c=='rest':
  for p in ARM.pose.bones:p.matrix_basis=I4.copy()
  ARM.animation_data.use_nla=False;ARM.animation_data.action=None
 elif 'BUILD' in globals() and c in BUILD:ARM.animation_data.use_nla=False;ARM.animation_data.action=None;BUILD[c][1](ARM,int(f))
 else:a=D.actions[c];ARM.animation_data.use_nla=False;ARM.animation_data.action=a;ARM.animation_data.action_slot=a.slots[0];S.frame_set(int(f))
 bpy.context.view_layer.update();m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 m.transform(Matrix.Translation((i*1.05,0,0))@T(r=(float(el),0,0))@T(r=(0,0,-float(az)))@Matrix.Scale(1/float(sz),4)@Matrix.Translation(-V([float(x) for x in t.split(',')])));out.append(m)
for o in list(D.objects):
 if o.type in('MESH','ARMATURE'):D.objects.remove(o)
S.world=D.worlds.new('w');studio();[S.collection.objects.link(D.objects.new('v',m)) for m in out]
c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=len(L)*1.05;o=D.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=((len(L)-1)*.525,-30,0);o.rotation_euler=(pi/2,0,0);c.clip_end=100
S.render.resolution_x=min(2000,len(L)*620);S.render.resolution_y=int(S.render.resolution_x/len(L)/1.05);S.cycles.samples=12;S.render.filepath=ROOT+'/work/%s.png'%ARGS[1];bpy.ops.render.render(write_still=True)
