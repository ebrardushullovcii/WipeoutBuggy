from mathutils import Matrix as M
# add terminal fitting bones to retain uniform parent transforms
for b in ['pelvis','spine','chest','thigh.R','thigh.L','calf.R','calf.L','foot.R','foot.L','forearm.R','forearm.L','upperarm.R','upperarm.L']:
 a=bind[b][0];bind['fit_'+b]=(a,a+Z*41,b)
for b in ['pelvis','spine','chest']:
 a=bind[b][0];bind['fit_front_'+b]=(a,a-Y*41,b)
arm=bpy.data.armatures.new('Kevin | Roadster');rig=bpy.data.objects.new('Kevin_Rig',arm);s.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for key,(a,b,parent) in bind.items():
 eb=arm.edit_bones.new(key);eb.head=a*.001;eb.tail=b*.001
 if parent:eb.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
o.parent=rig;mod=o.modifiers.new('Skin | Kevin','ARMATURE');mod.object=rig
groups={k:o.vertex_groups.new(name=k) for k in bind}
for j,w in enumerate(weights):
 for key,val in (w if type(w)==dict else {w:1}).items():
  if tags[j]!='Lining' and 'fit_'+key in bind:key='fit_'+key
  if key in ('fit_spine','fit_chest','fit_pelvis') and tags[j] in ('Racing suit','Jacket'):
   x,y,z=verts[j]*1000
   # bring the centre of the garment forward between the fixed racing belts
   frac=max(0,min(1,-y/151))*max(0,1-(abs(x)/102)**3)
   if frac>0:groups['fit_front_'+key[4:]].add([j],val*frac,'REPLACE')
   val*=1-frac
  if val>0:groups[key].add([j],val,'REPLACE')
arm.display_type='STICK'
arm.collections.new('Silhouette adjustments')
main=arm.collections.new('Pilot')
hairbones=arm.collections.new('Badge, note and expression')
for b in arm.bones:
 for old in list(b.collections):old.unassign(b)
 if b.name.startswith('fit_'):arm.collections['Silhouette adjustments'].assign(b)
 elif b.name.startswith(('eye','brow','iris','cowlick','note','curl','cord','card','cup','tie','gear','collar')):hairbones.assign(b)
 else:main.assign(b)
arm.collections['Silhouette adjustments'].is_visible=False
def mat3(rot,tr):return M.Translation(tr*.001)@rot.to_4x4()
def frame(d,v):
 a=norm(d);b=norm(a.cross(v));return cols(a,b.cross(a),b)
def move(m,p):return (m@(p*.001))*1000
def direction(a,b,u,v):return frame(b,v)@frame(a,u).transposed()
def make(drive,t=0):
 out={}
 def pose(name,pos,q=I,scale=None):
  a=bind[name][0]
  out[name]=mat3(q,pos)@mat3(I,-a)
  if 'fit_'+name in bind:out['fit_'+name]=mat3(q@(M.Diagonal(V(scale)) if scale else I),pos)@mat3(I,-a)
 def aim(name,st,en,ref=Y,ref2=Y,scale=None):
  pose(name,st,direction(bind[name][1]-bind[name][0],en-st,ref,ref2),scale)
 pose('root',Z*0)
 bike=drive==2
 bob=sin(3*t)+.26*sin(6*t+.42)
 bend=R('Y',3*sin(t))@R('X',16+2*bob)
 P=V((0,142,969))
 def torso(p):return P+bend@(p-hip)
 if bike:
  for k in ('pelvis','spine','chest','neck'):pose(k,torso(bind[k][0]),bend)
  C=torso(Z*931)+Z*10*bob
  rot=R('Z',7*sin(t+.4))@R('Y',5*sin(t-.4))@R('X',3+2*sin(3*t-.52))
  pose('head',C+rot@(head-Z*H),rot)
 elif drive:
  bounce=bob
  P0=V((-299,70,857));P1=V((-299,88,963));P2=V((-299,114,1100));P3=V((-299+5*sin(t),82,1286+4*bounce));P4=V((-299+6*sin(t),48,1323+6*bounce))
  C=V((-299+6*sin(t),-5+2*cos(t*3),1521+7*bounce))
  rot=R('Z',9*sin(t)+3*sin(2*t))@R('Y',-3*sin(t+.4))@R('X',-3+1.5*sin(t*3-.4))
  pose('pelvis',P0,I,(.33,.17,.89));pose('spine',P1,I,(.35,.18,1.49));pose('chest',P2,R('Y',sin(t))@R('X',-9),(.49,.20,1.46))
  pose('neck',P3);rot=rot*.91;pose('head',C+rot@(head-Z*H),rot)
 else:
  pose('pelvis',hip);pose('spine',waist,R('Z',-2));pose('chest',chest,R('Z',-6)@R('Y',-5))
  pose('neck',move(out['chest'],neck),R('Y',-4))
  C=V((8,-30,941));rot=R('Z',-5)@R('X',3)@R('Y',-9)
  pose('head',C+rot@(head-Z*H),rot)
 def carry(k,parent,q=I,delta=Z*0):
  a=bind[k][0]
  out[k]=out[parent]@mat3(q,a+delta)@mat3(I,-a)
 carry('cowlick','head',R('Y',(7 if drive else 2)*sin(3*t-1.1))@R('X',(-16 if drive else 0)+7*sin(6*t-.6)))
 flap=(9+7*sin(6*t-.4)) if drive else 0
 carry('note','head',R('X',flap*.35))
 carry('curl','note',R('X',flap*1.5+(5*sin(6*t-1.7) if drive else 0)))
 for d,side in [(-1,'.R'),(1,'.L')]:
  blink=exp(-((t-4.1)/.17)**2)+exp(-((t-4.6)/.15)**2)
  carry('brow'+side,'head',R('Y',3*sin(2*t+d)),Z*(5*sin(2*t+d)-7*blink))
  carry('eye'+side,'head',M.Diagonal(V((1,1,1-.47*blink))))
  carry('iris'+side,'eye'+side,R('Z',-9*sin(t+.5) if drive else 5))
 for b,stretch in [('pelvis',13),('spine',19),('chest',64)]:
  out['fit_front_'+b]=mat3(I,-Y*stretch*(1 if drive==1 else 0))@out['fit_'+b]
 if drive==1:
  pose('collar',V((-299,49,1280)),I*.37)
  for k in ('tie','gear'):pose(k,V((-299,35,1096)),I*.2)
 else:
  carry('collar','chest')
  if bike:
   carry('tie','chest',R('X',9+4*sin(3*t-.5))@R('Z',5*sin(2*t))@M.Diagonal(V((.9,.8,.62))))
   carry('gear','chest')
  else:carry('tie','chest',R('X',2));carry('gear','chest')
 # The badge hangs in front of him, or flies out at the side like a very small kite
 A,B=bind['cord'][0],bind['card'][0]
 if drive:
  end=C+V((-545+12*sin(2*t),26+22*sin(3*t-.4),158+16*sin(3*t-1.2)))
  start=V((-299-62,62,1325)) if drive==1 else out['chest']@(V((-95,20,712))*.001)*1000
  u0,u1=B-A,end-start
  q=frame(u1,Z)@M.Diagonal(V((u1.length/u0.length,.8,.8)))@frame(u0,X).transposed()
  out['cord']=mat3(q,start)@mat3(I,-A)
  pose('card',end,R('Z',9*sin(3*t-1.9)-4)@R('Y',17+9*sin(3*t-1.4))@R('X',7*sin(6*t))*(2.05 if drive==1 else 1.75))
 else:
  carry('cord','chest');carry('card','cord',R('Y',-4)@R('Z',-5))
 for d,side in [(-1,'.R'),(1,'.L')]:
  th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
  J,K,L,T,U,F,G=[bind[k][0] for k in [th,ca,ft,cl,ua,fa,ha]]
  if bike:
   j=V((d*115,133,971));k=V((d*242,-102,889));l=V((d*260,8,697))
   aim(th,j,k,Y,Z,(.94,.9,1.61));aim(ca,k,l,X,X,(1,1,1.22))
   pose(ft,l,R('Z',d*8))
   u=torso(U);f=V((d*297,-1,1097+9*bob+d*7*sin(t)))
   aim(cl,torso(T),u)
   hand=R('X',-9)@R('Y',-90*d)
   g=V((290*d,-232,1160))+hand@Y*57
   aim(ua,u,f,Y,Y,(1,1,1.08));aim(fa,f,g,X,X,(1,1,1.14))
  elif drive:
   j=P0+X*d*108-Y*25-Z*30;k=V((-299+d*105,-285,851));l=V((-299+d*91,-249,623))
   aim(th,j,k,Y,Z,(.414,.44,1.85));aim(ca,k,l,Y,Y,(.82,.78,1.31));pose(ft,l,R('X',-70),(.75,.71,.66))
   a=V((-299,38,1290));u=V((-299+d*146,24,1269+4*bounce))
   angle=.16*sin(t)+.047*sin(2*t+.5)
   up=V((0,-.539,.842));axis=X.cross(up)
   turn=M.Rotation(angle+d*.46,3,axis)
   grip=V((-299,-92,1133))+turn@X*d*191
   hand=turn@cols(X,-axis,up)@R("X",13)
   g=grip+hand@Y*65
   f=V((-299+d*207,17,1100+d*13*sin(t)))
   aim(cl,a,u);aim(ua,u,f,Y,Y,(.61,.45,.99));aim(fa,f,g,X,X,(.61,.64,.8))
  else:
   # toes in, trying to take up less room
   j=J;k=K-X*d*2-Y*8;l=L+X*d*17+Y*(d*13)
   aim(th,j,k);aim(ca,k,l);pose(ft,l,R('Z',-d*13))
   a=move(out['chest'],T);u=move(out['chest'],U)
   # "Me?" with the left, somebody else's coffee in the right
   f=u+V((84,-70,-124) if d>0 else (-83,-52,-132))
   g=f+V((-52,-122,84) if d>0 else (22,-146,34))
   hand=R('Z',-84)@R('Y',4)@R('X',-10) if d>0 else R('Z',14)@R('Y',-13)@R('X',-6)
   aim(cl,a,u);aim(ua,u,f);aim(fa,f,g,X,X)
  pose(ha,g,hand)
  if d<0:
   if drive==1:pose('cup',V((-299,35,1096)),I*.2)
   elif drive:pose('cup',torso(V((0,-20,560))),bend*.2)
   else:carry('cup',ha,R('Y',3)@R('Z',-15))
  for k in ('thumb_01','thumb_02'):out[k+side]=out[ha]
  for i in range(6):
   b='index'+str(i)+side
   if drive or d<0:out[b]=out[ha];continue
   start,end,parent=bind[b]
   pos=move(out[parent],start)
   aim(b,pos,pos+hand@V((-.42,-.9+.05*i,.04)),Z,hand@Z)
 return out
def apply(drive,t):
 out=make(drive,t)
 locs={}
 for b in rig.pose.bones:
  rest=b.bone.matrix_local
  locs[b.name]=out[b.name]@rest
  if b.parent:
   local=rest.inverted()@b.parent.bone.matrix_local@locs[b.parent.name].inverted()@locs[b.name]
  else:local=rest.inverted()@locs[b.name]
  b.matrix_basis=local
 bpy.context.view_layer.update()
def action(name,drive,length):
 a=bpy.data.actions.new(name);a.use_fake_user=True;rig.animation_data_create();rig.animation_data.action=a
 prev={}
 for f in range(length+1):
  apply(drive,tau*f/48 if length>2 else 0)
  for b in rig.pose.bones:
   if f and b.rotation_quaternion.dot(prev[b.name])<0:b.rotation_quaternion.negate()
   prev[b.name]=b.rotation_quaternion.copy()
   for p in ['location','rotation_quaternion','scale']:b.keyframe_insert(p,frame=f+1,group=b.name)
 return a
stand=action('Garage',False,1);sit=action('Seated',True,1);looping=action('Drive',True,48)
saddle=action('Saddle',2,1);ride=action('Ride',2,48)
rig.animation_data.action=stand;s.frame_set(1)
if os.getenv('EXPORT'):exec(open('source/export.py').read())
