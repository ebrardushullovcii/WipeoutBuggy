# Quick looks at the hotel: view_hotel.py <place> <out> <stage:clip:frame:turn:height:x,y,z:size:distance> ...
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read(),'base','exec'))
W_=ARGS[0];D=bpy.data;S=begin();S.collection.children.keys();globals()['COL']=S.collection;MAT.clear();materials(W_)
def flag_up(t):return ease([(38,0),(44,1),(48,.55),(52,1.12),(56,1)],t)
exec(open(SRC+'/hotel.py').read());rig=hotel_rig();out=[];made={};L=ARGS[2:]
for i,q in enumerate(L):
 st,c,f,az,el,t,sz,d=q.split(':');d=int(d);names=st.split('+')
 for n in names:
  if (n,d) not in made:made[n,d]=STAGES[n](W_.lower(),d,rig);print('TRIS',n,d,tris(made[n,d]),[round(x,2) for x in made[n,d].dimensions])
 place(rig,HOTEL[c][1](int(f)) if c!='rest' else {});bpy.context.view_layer.update()
 for n in names:
  m=D.meshes.new_from_object(made[n,d].evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(Matrix.Translation((i*1.05,0,0))@T(r=(float(el),0,0))@T(r=(0,0,-float(az)))@Matrix.Scale(1/float(sz),4)@Matrix.Translation(-V([float(x) for x in t.split(',')])));out.append(m)
for o in list(D.objects):D.objects.remove(o)
S.world=D.worlds.new('w');studio();[S.collection.objects.link(D.objects.new('v',m)) for m in out]
c=D.cameras.new('c');c.type='ORTHO';c.ortho_scale=len(L)*1.05;o=D.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=((len(L)-1)*.525,-30,0);o.rotation_euler=(pi/2,0,0);c.clip_end=100
S.render.resolution_x=min(2000,len(L)*900);S.render.resolution_y=int(S.render.resolution_x/len(L)/1.05);S.cycles.samples=12;S.render.filepath=ROOT+'/work/%s.png'%ARGS[1];bpy.ops.render.render(write_still=True)
