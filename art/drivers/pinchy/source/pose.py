helpers=shapes & {v[2] for v in bind.values()}
for k in sorted(helpers):
 p=bind[k][0];bind['fit_'+k]=(p,p+Z*34,k)
arm=bpy.data.armatures.new('Pinchy | Decapod');rig=bpy.data.objects.new('Pinchy_Rig',arm);s.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for key,(a,b,parent) in bind.items():
 eb=arm.edit_bones.new(key);eb.head=a*.001;eb.tail=b*.001
 if parent:eb.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
o.parent=rig;mod=o.modifiers.new('Skin | Pinchy','ARMATURE');mod.object=rig
groups={k:o.vertex_groups.new(name=k) for k in bind}
for j,w in enumerate(weights):
 for key,val in (w if type(w)==dict else {w:1}).items():
  if 'fit_'+key in bind:key='fit_'+key
  groups[key].add([j],val,'REPLACE')
arm.display_type='STICK'
cats={k:arm.collections.new(k)for k in ['Pilot','Stalks','Claws','Legs','Streamers','Fit']}
for b in arm.bones:
 for old in list(b.collections):old.unassign(b)
 c='Fit' if b.name.startswith('fit_') else 'Stalks' if b.name.startswith(('eye','iris','brow','stalk')) else 'Streamers' if b.name in signals else 'Claws' if b.name.startswith(('arm','wrist','palm','nipper','crusher')) else 'Legs' if b.name.startswith(('merus','shin','toe')) else 'Pilot'
 cats[c].assign(b)
cats['Fit'].is_visible=False
def T(v):return M.Translation(v*.001)
def frame(z,ref):
 z=norm(z);x=norm(ref.cross(z));return cols(x,z.cross(x),z)
def make(mode,t):
 out={};car=mode==1;bike=mode==2
 def put(k,p,q=I,scale=1):
  a=bind[k][0];out[k]=T(p)@q.to_4x4()@T(-a)
  if k in shapes:
   S=M.Diagonal(V(scale)) if isinstance(scale,tuple) else I*scale
   out['fit_'+k if k in helpers else k]=T(p)@(q@S).to_4x4()@T(-a)
 def point(k,p):return out[('fit_' if k in helpers else '')+k]@(p*.001)*1000
 def segment(k,p,end,r,ref=Y):
  v=bind[k][1]-bind[k][0]
  put(k,p,frame(end-p,ref)@frame(v,Y).transposed(),(r,r,(end-p).length/v.length))
 put('root',Z*0)
 bob=sin(3*t)+.22*sin(6*t)
 if car:
  C=V((-299+7*sin(t),0,1509+7*bob));Q=R('Z',4*sin(t))@R('Y',-2*sin(t+.4))@R('X',-2+1.6*bob)
  put('pelvis',V((-299,63,963)),R('X',8),(.27,.17,2.5))
  put('head',C,Q,(.86,.82,.76))
 elif bike:
  C=V((14*sin(t),27,1302+12*bob));Q=R('Z',7*sin(t))@R('Y',5*sin(t+.5))@R('X',7+2*bob)
  put('pelvis',V((0,133,953)),R('X',12),(.87,.87,1.30))
  put('head',C,Q,(.85,.87,.9))
 else:
  C=Z*H;Q=R('Y',6)@R('Z',-6)
  put('pelvis',Z*305);put('head',C,Q)
 # Two fabric tails share a five-link chain outside the cage.
 start=point('head',tailstart)
 for j,k in enumerate(signals):
  yaw=([-4,-16,-32,-40,-52] if mode else [-46,-51,-50,-38,-27])[j]
  pitch=([10,18,12,6,0] if mode else [4,10,12,22,22])[j]
  q=R('Z',yaw+8*sin(t*2-.58*j))@R('Y',pitch+7*sin(3*t-.71*j))@R('X',8*sin(2*t-.9*j))
  length=1.24 if car else .96 if bike else .77
  put(k,start,q*length);start-=q@X*(116*length)
 blink=exp(-((t-4.03)/.215)**2)
 for d,sd in [(-1,'.R'),(1,'.L')]:
  base=point('head',bind['stalk'+sd][0])
  k= .70 if car else .93 if bike else 1
  pos=C+Q@V((d*(146+7*sin(2*t+.4*d))*k,-65*k,(271+12*d if car else 347-25*d)*k+8*sin(3*t+.7*d)))
  segment('stalk'+sd,base,pos,k)
  look=Q@R('Z',d*5+4*sin(t+.25))@R('Y',d*5*sin(t*2))
  sc=(k,k,k*(1-.50*blink))
  put('eye'+sd,pos,look,sc)
  put('iris'+sd,pos,look@R('Z',1.7*sin(t+.2)),sc)
  put('brow'+sd,pos+look@Z*(k*(103+8*sin(2*t+d)-48*blink)),look@R('Y',d*(-12+6*sin(2*t))+(7 if not mode else 0)),k)
  for i in range(4):
   h,l,f=[k+str(i)+sd for k in ['merus','shin','toe']]
   if car:
    a=V((-299+d*([42,43,35,40][i]),[57,53,42,38][i],[945,918,939,914][i]))
    b=V((-299+d*(66+22*i),-206-23*i,866-9*i))
    c=V((-299+d*(62+20*i),-256+6*i,695-10*i))
    e=c+V((0,-68,-60));r=.35
   elif bike:
    a=V((d*103,73+40*i,1020+5*i))
    b=V((d*(239+8*i),-107+81*i,951+8*i+5*sin(3*t+i)))
    c=V((d*(268+12*i),-116+56*i,769+10*i))
    e=V((d*(242+13*i),-146+60*i,603));r=.72
   else:
    a=bind[h][0]
    b=V((d*[279,362,383,316][i],[-198,-61,85,201][i],393-7*i+d*18))
    c=V((d*[315,438,497,414][i],[-265,-83,119,271][i],172-8*i))
    e=V((d*[261,413,481,382][i],[-286,-95,131,300][i],[3.14,2.26,-.08,-1.57][i]));r=1
   segment(h,a,b,r);segment(l,b,c,r);segment(f,c,e,r)
  if car:
   up=V((0,-.539,.842));axis=norm(X.cross(up))
   turn=M.Rotation(.16*sin(t)+.047*sin(2*t+.5)+d*.63,3,axis)
   target=V((-299,-92,1133))+turn@X*d*191
   q=turn@cols(X,up,axis);size=.52
   w=target-q@Z*(219*size)
   a=V((-299+d*103,8,1355));b=V((-299+d*218,17,1108+9*d*sin(t)));r=.54
  elif bike:
   target=V((d*290,-232,1160));q=cols(Z,-X,-Y);size=.62
   w=target-q@Z*(219*size)
   a=point('head',bind['arm'+sd][0]);b=V((d*367,26,1064+10*bob));r=.84
  else:
   a=point('head',bind['arm'+sd][0])
   b=V((-410,-14,537) if d<0 else (423,6,365))
   w=V((-462,-144,693) if d<0 else (454,-161,455))
   q=R('Z',d*8)@R('Y',-21 if d<0 else 28)@R('X',12)
   r=1;size=1.16 if d<0 else 1
  segment('arm'+sd,a,b,r);segment('wrist'+sd,b,w,r,X)
  put('palm'+sd,w,q,size)
  for j,n in [(1,'crusher'),(-1,'nipper')]:
   name=n+sd;p=point('palm'+sd,bind[name][0])
   put(name,p,q@R('Y',j*(1 if mode else 17 if d<0 else 8)),size)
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
