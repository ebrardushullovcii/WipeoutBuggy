# Two towers on the line, and the whole crowd walks right through it
# PLACE 1 230
from mathutils.bvhtree import BVHTree
W=weapon('lightning-link');ZP=[('Surfer_Zapped',f) for f in(1,4,7,10)];surfers(ZP+[('Surfer_Frazzled',f) for f in(4,12,19)],big=(1,15));breakers([('Breaker_Blowdry',8),('Breaker_Blowdry',26)])
def xray(file,arm_clip,names,f):
 c,o=bring(ROOT+'/%s.blend'%file,lambda n:n not in('Key','Rim','Fill'));arm=next(x for x in o if x.type=='ARMATURE');arm.animation_data.use_nla=True
 for t in arm.animation_data.nla_tracks:t.mute=t.name!=arm_clip
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();r=[D.meshes.new_from_object(x.evaluated_get(dg),depsgraph=dg) for x in o if x.name.split('.')[0] in names];drop(c);return r
XR=[xray('surfer-last','Surfer_Zapped',('XRay_Surfer_Body','XRay_Surfer_Bones'),f) for f in(2,8)];XB=xray('breaker-last','Breaker_Blowdry',('XRay_Breaker_Body','XRay_Breaker_Bones'),8)
A_,B_=[on(D.objects['TowerSquare_%02d'%i].matrix_world.translation) for i in(6,8)];mid=(A_+B_)/2;u=(B_-A_).cross(Z).normalized();u=u if SIDE_>0 else -u
C=on(mid-u*17);h=yaw(u);cam=on(C-u*7.2+(B_-A_).normalized()*1.2,5.0)
def tower(file,keep_,p,look):
 with D.libraries.load(ART+'/'+file) as (a,b):b.objects=[n for n in a.objects if keep_(n)]
 o=[x for x in b.objects if x];M=Matrix.Translation(p)@T(r=(0,0,yaw(look-p)));vs,fs=[],[]
 for x in o:
  if x.name not in S.collection.objects and x.name not in ACT.objects:ACT.objects.link(x)
 bpy.context.view_layer.update()
 for x in o:
  if x.parent is None or x.parent not in o:x.matrix_world=M@x.matrix_world
  x.hide_render=x.type!='MESH'
 bpy.context.view_layer.update()
 for x in o:
  if x.type=='MESH':k=len(vs);vs+=[x.matrix_world@v.co for v in x.data.vertices];fs+=[[k+i for i in q.vertices] for q in x.data.polygons]
 return BVHTree.FromPolygons(vs,fs)
TW=[tower('lightning-tower/lightning-tower.blend',lambda n:n.startswith('LW_'),A_,C),tower('freezer/freezer.blend',lambda n:n.startswith(('Core_','Cap_','Bill_')),B_,C)]
level_=2;BM=buggy(C,h,0,0,[([m for m in piece(W['Cat'],'Cat_Zap',3) if not any(k in m.name for k in('Balloon_3','Balloon_4'))],spot(SPOTS_['Cat'][0]))])
for x in W.values():x.hide_render=False
BT={(c,s):W['Bolt_%d_%s'%(c,s)] for c in(1,2) for s in 'ABC'}
def link(c,tw,p,hz):
 # from the balloon on the cat to the paw on the tower
 a=BM@spot(SPOTS_['Cat'][0])@W['Link_Spot_%d'%c].matrix_world.translation;d_=V((p.x-a.x,p.y-a.y,0)).normalized();o=V((a.x,a.y,p.z+hz));hit_,n_,i_,l_=tw.ray_cast(o,d_);e=hit_ if hit_ else p+Z*hz
 PB=[m for m in piece(W['Link_Paw'],'Paw_Knead',5) if 'Balloon' not in m.name or 'Balloon_%d'%c in m.name];put(PB,Matrix.Translation(e)@T(r=(0,0,yaw(-d_)),s=1.5))
 e=e-d_*.6;L=(e-a).length;n=round(L/2);q=(e-a)/n;R_=q.to_track_quat('-Y','Z').to_matrix().to_4x4()
 for i in range(n):
  s='ABC'[(i*2+c)%3];m=BT[c,s].data;x=D.objects.new('bolt',m);ACT.objects.link(x);x.matrix_world=Matrix.Translation(a+q*i)@R_@T(r=(0,(i*137)%360,0),s=(1.35,q.length/2,1.35))
  if i%4==2:put(piece(W['Spark_Mouse'],'Mouse_Run',1+(i*3)%8),Matrix.Translation(a+q*(i+.4)+Z*.16)@R_@T(s=1.5))
 return a,e,d_
LK=[link(1,TW[0],A_,2.6),link(2,TW[1],B_,2.6)]
seen=[]
for k,(a,e,d_) in enumerate(LK):
 s_=V((d_.y,-d_.x,0))
 for j,(t,o) in enumerate(((.34,.3),(.50,-.5),(.64,.6),(.80,-.4),(.42,-1.9),(.72,2.0))):
  q=on(a.lerp(e,t)+s_*o);w=yaw(cam-q)+U(-25,25);M=Matrix.Translation(q+Z*(.12 if j<4 else 0))@T(r=(0,0,w));seen.append(q)
  if j<4:put(XR[j%2],M) if (j+k)%2 else put(ACTS[ZP[(j+2*k)%4]],M)
  else:put(ACTS['Surfer_Frazzled',(4,12,19)[(j+k)%3]],M)
b0=on(LK[0][0].lerp(LK[0][1],.56)-u*2.6);put(ACTS['Breaker_Blowdry',26],Matrix.Translation(b0)@T(r=(0,0,yaw(cam-b0)+10)));b1=on(LK[1][0].lerp(LK[1][1],.60)-u*2.4);put(XB,Matrix.Translation(b1)@T(r=(0,0,yaw(cam-b1)-10)));seen+=[b0,b1]
crowd(mid-u*2,u,54,9,17,keep=lambda q:all((q-z).xy.length>1.6 for z in seen) and (q-A_).xy.length>4.6 and (q-B_).xy.length>4.6,look=tuple(C),bigs=.08)
camera(cam,on(C+u*9,3.1)+(B_-A_).normalized()*1.6,22);render()
