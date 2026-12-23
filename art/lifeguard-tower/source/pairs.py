"""Film strips of lifeguard and surfer together, before anything is saved.   sh run.sh "pairs" pairs.py guard|muscle|hunk surfer|breaker Grab,CarryRun,Toss [turn]"""
import sys,os;os.environ['ONLY']='none';A_=sys.argv[sys.argv.index('--')+1:]
exec(compile(open('build.py').read(),'build.py','exec'))
KIND,WHO,CL=A_[0],A_[1],A_[2].split(',');TURN=float(A_[3]) if len(A_)>3 else 40;LOOK=os.getenv('LOOK','kip');s=bpy.context.scene;h=GK[KIND]['h'];N=8;WD=(3.4 if WHO=='surfer' else 4.4)*(h if KIND!='guard' else 1)*(1.25 if KIND=='hunk' else 1);HT=(3.0 if WHO=='surfer' else 3.4)*max(1,h*.92)
f,a=CREW_[WHO]
with bpy.data.libraries.load(D+'/../surfers/'+f+'.blend') as (x,y):y.objects=['surfer-'+LOOK+'_LOD0' if WHO=='surfer' else 'tower-breaker_LOD0']
src=y.objects[0];VG={g.index:g.name for g in src.vertex_groups};SV=[v.co.copy() for v in src.data.vertices];SW=[[(VG[g.group],g.weight) for g in v.groups if g.weight>.004] for v in src.data.vertices]
def dude(M,at):
 me=src.data.copy();me.vertices.foreach_set('co',[c for p,w in zip(SV,SW) for c in sum(((M[b]@p)*k for b,k in w),V((0,0,0)))]);me.update();o=bpy.data.objects.new('S',me);s.collection.objects.link(o);o.matrix_world=at;return o
start();guard(KIND,flt=False,fine=.8);V0=list(G.vs);W0=weights(V0,bones(KIND),0);base=done('Base',O);P.pop('Base');base.hide_render=True
def lady(M,at):
 me=base.data.copy();me.vertices.foreach_set('co',[c for p,w in zip(V0,W0) for c in sum(((M[b]@p)*k for b,k in w),V((0,0,0)))]);me.update();o=bpy.data.objects.new('L',me);s.collection.objects.link(o);o.matrix_world=at
SM_={'Grab':'Grabbed','CarryRun':'Carried','Toss':'Tossed'}
for r,c in enumerate(CL):
 L=CLIPS[c][0]
 for i in range(N):
  t=L*i/(N if CLIPS[c][1] else N-1);at=Matrix.Translation(((i-(N-1)/2)*WD,0,(len(CL)-1-r)*HT))@Matrix.Rotation(radians(TURN),4,'Z');A=move(KIND,c,t);lady(A,at)
  if c in SM_:
   if c!='Toss' or t<=RELEASE:dude(surfer_move(KIND,WHO,SM_[c],t),at)
   else:
    q=(t-RELEASE)/30
    if q<.7:dude(surfer_move(KIND,WHO,'Flying',(t-RELEASE)%26),at@T3(V(release(KIND,WHO))+V((0,-9*q,6*q-4.9*q*q))))
  elif c=='ArmfulRun':[dude(surfer_move(KIND,WHO,'Hugged',(t+i_*11)%40),at@A['chest']@m) for i_,m in enumerate(armful())]
  elif c=='ScoopUp':
   for i_,m in enumerate(armful()):
    k=max(0,min(1,(t-13-i_*.8)/9));e=A['chest']@m;st=T3(((i_-3)*.95,-3.1-.5*(i_%2),.69));p=st.translation.lerp(e.translation,k)+V((0,0,1.2*sin(pi*k)));M=Matrix.Translation(p)@st.to_quaternion().slerp(e.to_quaternion(),k).to_matrix().to_4x4();dude(surfer_move(KIND,WHO,'Hugged',(t+i_*11)%40),at@M)
  elif c=='ArmfulToss' and t<=ALL_RELEASE:[dude(surfer_move(KIND,WHO,'Hugged',(t+i_*11)%40),at@A['chest']@m) for i_,m in enumerate(armful())]
 z=(len(CL)-1-r)*HT;b=bpy.data.meshes.new('f');w=WD*N/2;b.from_pydata([(-w,-1.5*h,z),(w,-1.5*h,z),(w,1.5*h,z),(-w,1.5*h,z)],[],[(0,1,2,3)]);q=bpy.data.objects.new('f',b);s.collection.objects.link(q);m=bpy.data.materials.new('f');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.72,.56,.36,1);b.materials.append(m)
exec(open('film.py').read().split("s.render.engine='CYCLES'",1)[1].join(["s.render.engine='CYCLES'",""]).split("c=bpy.data.cameras.new('c')")[0])
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o;c.type='ORTHO';c.ortho_scale=max(WD*N,HT*len(CL));zc=HT*len(CL)/2-.1*h;o.location=(0,-90,zc+9);o.rotation_euler=(V((0,0,zc))-o.location).to_track_quat('-Z','Y').to_euler();c.clip_end=400
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';px=int(os.getenv('PX','1500'));s.render.resolution_x=px;s.render.resolution_y=int(px*HT*len(CL)/(WD*N));s.render.filepath=SRC+'/work/pairs-%s-%s-%s.png'%(KIND,WHO,CL[0]);bpy.ops.render.render(write_still=True);print('OUT pairs',KIND,WHO,CL)
