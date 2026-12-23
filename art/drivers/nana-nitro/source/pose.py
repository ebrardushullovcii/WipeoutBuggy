from mathutils import Matrix as M
# add terminal fitting bones to retain uniform parent transforms
for b in ['pelvis','spine','chest','thigh.R','thigh.L','calf.R','calf.L','foot.R','foot.L','forearm.R','forearm.L','upperarm.R','upperarm.L']:
 a=bind[b][0];bind['fit_'+b]=(a,a+Z*41,b)
for b in ['pelvis','spine','chest']:
 a=bind[b][0];bind['fit_front_'+b]=(a,a-Y*41,b)
arm=bpy.data.armatures.new('Nana | Roadster');rig=bpy.data.objects.new('Nana_Rig',arm);s.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for key,(a,b,parent) in bind.items():
 eb=arm.edit_bones.new(key);eb.head=a*.001;eb.tail=b*.001
 if parent:eb.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
o.parent=rig;mod=o.modifiers.new('Skin | Nana','ARMATURE');mod.object=rig
groups={k:o.vertex_groups.new(name=k) for k in bind}
for j,w in enumerate(weights):
 for key,val in (w if type(w)==dict else {w:1}).items():
  if tags[j]!='Lining' and 'fit_'+key in bind:key='fit_'+key
  if key in ('fit_spine','fit_chest','fit_pelvis') and tags[j] in ('Racing suit','Cardigan'):
   x,y,z=verts[j]*1000
   # bring the centre of the garment forward between the fixed racing belts
   frac=max(0,min(1,-y/151))*max(0,1-(abs(x)/102)**3)
   if frac>0:groups['fit_front_'+key[4:]].add([j],val*frac,'REPLACE')
   val*=1-frac
  if val>0:groups[key].add([j],val,'REPLACE')
arm.display_type='STICK'
arm.collections.new('Silhouette adjustments')
main=arm.collections.new('Pilot')
hairbones=arm.collections.new('Bun and silk ribbons')
for b in arm.bones:
 for old in list(b.collections):old.unassign(b)
 if b.name.startswith('fit_'):arm.collections['Silhouette adjustments'].assign(b)
 elif b.name in tw or b.name=="chignon":hairbones.assign(b)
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
 if drive:
  bounce=sin(3*t)+.32*sin(6*t+.2)
  P0=V((-299,70,857));P1=V((-299,88,963));P2=V((-299,114,1100));P3=V((-299+5*sin(t),82,1286+4*bounce));P4=V((-299+6*sin(t),48,1323+6*bounce))
  C=V((-299+10*sin(t),15+3*cos(t*3),1531+9*bounce))
  rot=R('Z',5*sin(t))@R('Y',-3*sin(t+.4))@R('X',-3+2*sin(t*3-.4))
  pose('pelvis',P0,I,(.33,.17,.89));pose('spine',P1,I,(.35,.18,1.49));pose('chest',P2,R('Y',sin(t))@R('X',-9),(.49,.20,1.46))
  pose('neck',P3);pose('head',C+rot@(head-Z*H),rot)
 else:
  pose('pelvis',hip);pose('spine',waist,R('Z',-4));pose('chest',chest,R('Z',-8)@R('Y',-4))
  pose('neck',move(out['chest'],neck),R('Y',-4))
  C=V((-23,-69,914));rot=R('Z',6)@R('X',-3)@R('Y',7)
  pose('head',C+rot@(head-Z*H),rot)
 pose('chignon',C+V((-86,-36,1)) if drive else C,rot@R('Y',(-43+2*sin(3*t)) if drive else -5))
 for b,stretch in [('pelvis',13),('spine',19),('chest',64)]:
  out['fit_front_'+b]=mat3(I,-Y*stretch*(1 if drive else 0))@out['fit_'+b]
 pos=move(out['head'],tail[0]+Z*H)
 for i,key in enumerate(tw):
  if drive:q=R('Z',i*5+7*sin(2*t-i*.7))@R('X',i*4+9*sin(3*t-.85*i))@R('Y',-3+4*sin(t-i*.3))
  else:q=R('Z',21+6*i)@R('Y',[-18,-27,-27,-24][i])@R('X',[-23,-41,-52,-53][i])
  pose(key,pos,q);pos+=q@(tail[i+1]-tail[i])
 for d,side in [(-1,'.R'),(1,'.L')]:
  th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
  J,K,L,T,U,F,G=[bind[k][0] for k in [th,ca,ft,cl,ua,fa,ha]]
  if drive:
   j=P0+X*d*108-Y*25-Z*30;k=V((-299+d*105,-285,851));l=V((-299+d*91,-249,623))
   aim(th,j,k,Y,Z,(.414,.44,1.85));aim(ca,k,l,Y,Y,(.82,.78,1.31));pose(ft,l,R('X',-70),(.8,.75,.7))
   a=V((-299,38,1290));u=V((-299+d*146,24,1269+4*bounce))
   angle=.16*sin(t)+.047*sin(2*t+.5)
   up=V((0,-.539,.842));axis=X.cross(up)
   turn=M.Rotation(angle+d*.46,3,axis)
   grip=V((-299,-92,1133))+turn@X*d*191
   hand=turn@cols(X,-axis,up)@R("X",13)
   g=grip+hand@Y*65
   f=V((-299+d*207,17,1100+d*13*sin(t)))
   aim(cl,a,u);aim(ua,u,f,Y,Y,(.61,.45,.99));aim(fa,f,g,X,X,(.62,.65,.8))
  else:
   j=J;k=K+X*d*13+Y*(d*23);l=L+X*d*33+Y*(d*42)
   aim(th,j,k);aim(ca,k,l);pose(ft,l,R('Z',d*15))
   a=move(out['chest'],T);u=move(out['chest'],U)
   if d<0:
    f=u+V((-125,-43,-110));g=f+V((101,-112,-37));hand=R('Z',65)@R('X',32)@R('Y',-10)
   else:
    f=u+V((132,-100,-35));g=f+V((79,-67,135));hand=R('Z',-80)@R('X',-36)@R('Y',-8)
   aim(cl,a,u);aim(ua,u,f);aim(fa,f,g,X,X)
  pose(ha,g,hand)
  tn='thumb_01'+side;tt='thumb_02'+side
  if drive or d<0:out[tn]=out[tt]=out[ha]
  else:
   origin=g+V((-31,-5,50))
   end=origin+V((-6,-6,32))
   aim(tn,origin,end,Z,X)
   aim(tt,end,end+V((5,-6,29)),X,X)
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
stand=action('Garage',False,1);sit=action('Seated',True,1);looping=action('Nitro_Drive',True,48)
rig.animation_data.action=stand;s.frame_set(1)
if os.getenv('EXPORT'):exec(open('source/export.py').read())
