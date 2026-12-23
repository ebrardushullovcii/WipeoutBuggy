# Pictures of the super weapons in a big crowd on the coast map. shot.py <scene> [percent] [samples] [work|renders]
# Uses the map, crowd and splash helpers of bosses/source/shots.py. Only reads the sibling folders.
import sys,os,time
ROOT_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));AR=os.path.dirname(ROOT_);A=sys.argv[sys.argv.index('--')+1:];SC=A[0];PC=int(A[1]) if len(A)>1 else 40;SP=int(A[2]) if len(A)>2 else 12;WH=A[3] if len(A)>3 else 'work'
sys.argv=['x','--','van',str(PC),str(SP)];t=open(AR+'/bosses/source/shots.py',encoding='utf8').read();t=t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py')")];__file__=AR+'/bosses/source/shots.py';exec(t)
sys.path.insert(0,ROOT_+'/source');sys.dont_write_bytecode=True
def gpu(s,n):
 s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type!='CPU'
 s.cycles.device='GPU';s.cycles.samples=n
# heights from one prebuilt tree. Object.ray_cast re-evaluates the whole map after every placed surfer
from mathutils.bvhtree import BVHTree
_gt=BVHTree.FromPolygons([G.matrix_world@v.co for v in G.data.vertices],[p.vertices[:] for p in G.data.polygons]);_gh=height
def height(x,y):
 h=_gt.ray_cast(V((x,y,90)),V((0,0,-1)))[0];return h.z if h else 0
for q_ in((60,-20),(150,60),(-100,120)):
 if abs(height(*q_)-_gh(*q_))>.02:print('WARN height differs',q_,height(*q_),_gh(*q_))
_lib={};LAB=D.scenes.new('lab')   # pieces are posed in their own tiny scene, so the map is never re-evaluated
_ln={};_line=line
def line(k):
 if k not in _ln:_ln[k]=_line(k)
 return _ln[k]
def lib(f):
 if f not in _lib:
  with D.libraries.load(f) as (x,y):y.objects=x.objects
  c=D.collections.new('lib');LAB.collection.children.link(c);[c.objects.link(o) for o in y.objects if o];_lib[f]={o.name.split('.')[0]:o for o in y.objects if o}
  for o in y.objects:
   if o and o.type!='ARMATURE' and o.type!='MESH' and o.parent is None:o.location=(0,0,0)
 return _lib[f]
_st={}
def still(f,mesh,clip=None,frame=1):
 k=(mesh,clip,frame)
 if k not in _st:
  L=lib(f);o=L[mesh];a=o.find_armature()
  if a and a.animation_data:
   for t_ in a.animation_data.nla_tracks:t_.mute=t_.name!=clip
  LAB.frame_set(frame);dg=LAB.view_layers[0].depsgraph;me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);r=a or o
  while r.parent:r=r.parent
  me.transform(r.matrix_world.inverted()@o.matrix_world);_st[k]=me
 return _st[k]
_ps={}
def surfer(loc,ang,big=False,f=1,pitch=0,roll=0,sc=1,board=True):
 if not big:     # everyone but the tower breaker comes from the mixed crowd, which has the corrected mouth
  p_=V(loc);d_=(p_-CAM).length if 'CAM' in globals() else 20
  return [place(look(deal(p_,_kq),'Run',f,0 if d_<18 else 1 if d_<40 else 2,board),Matrix.Translation(p_)@Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y')@Matrix.Scale(sc,4))]
 F=AR+'/surfers/%s.blend'%('tower-breaker' if big else 'surfer');k=(big,f)
 if k not in _ps:
  L=lib(F);_ps[k]=[]
  for n,o in L.items():
   if o.type=='MESH':
    LAB.frame_set(f);dg=LAB.view_layers[0].depsgraph;ev=o.evaluated_get(dg);me=D.meshes.new_from_object(ev,depsgraph=dg);me.transform(ev.matrix_world);_ps[k].append((n,me))
 M=Matrix.Translation(V(loc))@(Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y'))@Matrix.Scale(sc,4)
 return [place(me,M) for n,me in _ps[k] if board or 'Riptide' not in n]
def place(me,M):o=D.objects.new(me.name,me);act.objects.link(o);o.matrix_world=M;return o
def facing(p,to,yaw=0,pitch=0,roll=0):d=V(to)-V(p);return Matrix.Translation(V(p))@Matrix.Rotation(math.atan2(d.y,d.x)+pi/2+radians(yaw),4,'Z')@Matrix.Rotation(radians(pitch),4,'X')@Matrix.Rotation(radians(roll),4,'Y')
def deck(p,to,roll=0,up=.35):
 # a flat thing seen from above, turned so its deck looks at the camera
 z=((V(to)-V(p)).normalized()+Z*up).normalized();y=(Z-z*z.z).normalized();x=y.cross(z);return Matrix.Translation(V(p))@Matrix((x,y,z)).transposed().to_4x4()@Matrix.Rotation(radians(roll),4,'Z')
def render():
 # other agents share the graphics card, so a full card is worth a second try
 for k in range(6):
  try:return bpy.ops.render.render(write_still=True)
  except RuntimeError as e:
   print('WARN',str(e)[:60],flush=True);time.sleep(8)
 raise SystemExit('no graphics memory')
def shots(cams):
 gpu(S,SP);S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=4;S.cycles.use_adaptive_sampling=True;S.render.use_persistent_data=False;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1600,1000,PC;S.render.image_settings.file_format='PNG'
 for n,p,tg,lens,ex in cams:
  c=D.objects.new('Shot',D.cameras.new('Shot'));S.collection.objects.link(c);c.location=p;c.rotation_euler=(V(tg)-V(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.clip_end=1600;S.camera=c
  if ex is not None:S.view_settings.exposure=ex
  S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n);print('OUT ready %.0f s'%(time.time()-T0),flush=True);render();print('OUT shot',n,'%.0f s'%(time.time()-T0),flush=True)
# ---- shared by the later scenes: a stretch of road, a crowd on it, and surfers in the poses of surfer-super.blend
SS=ROOT_+'/surfer-super.blend'
def stretch(k,i0,back=9.4,side=3.0,up=5.6,look=(13,2.2,1.8),keep=75):
 """The car stands at point i0 of road k and drives against the crowd. road(m, side): m metres ahead, side metres to the driver's right"""
 global road,j,a2,d2,n2,CAM,TGT,car,CM,HI;j,a2,d2,n2=at(k,i0,0);prune(j-d2*25,keep)
 def road(m,sd):i=int(max(5,min(len(line(k))-6,i0-m*2)));p,a,d,n=at(k,i,0);w=p-n*sd;return on(w.x,w.y),a
 CAM=on(*(j+d2*back+n2*side).xy,up);TGT=on(*road(look[0],look[1])[0].xy,look[2]);car=buggy(j+Z*.02,face_(a2+pi)-.05);bpy.context.view_layer.update();CM=car.matrix_world.copy();HI=on(*(j-d2*13).xy,0)
def hides(p,HERO,pad=.5):
 for h,r_ in HERO:
  u,w=p-CAM,h-CAM
  if u.length<w.length+1.5 and u.normalized().angle(w.normalized())<(r_+pad)/w.length:return True
 return False
CROWD=AR+'/surfers/crowd/surfer-crowd.blend';LOOKS=('kip','coco','finn','luna','bo','june');_cr={};_ac={};_near=[]
def look(name,action,frame,lod=1,board=True):
 """One of the six looks, frozen in any clip made for the shared skeleton"""
 k=(name,action,frame,lod,board)
 if k in _cr:return _cr[k]
 L=lib(CROWD);o=L['surfer-%s_LOD%d'%(name,lod)];a=o.find_armature()
 if not _ac:
  for f in(CROWD,SS,AR+'/more-weapons/surfer-actions.blend',ROOT_+'/surfer-dance.blend'):
   with D.libraries.load(f) as (x,y):y.actions=x.actions
   for q_ in y.actions:_ac.setdefault(q_.name.split('.')[0],q_)
  print('OUT clips',sorted(_ac),flush=True)
 q_=_ac.get(action) or next(v for n,v in sorted(_ac.items()) if action.lower() in n.lower())
 a.animation_data_create();a.animation_data.use_nla=False;a.animation_data.action=q_;a.animation_data.action_slot=q_.slots[0]
 for b in a.pose.bones:b.matrix_basis=Matrix()
 n=q_.frame_range;LAB.frame_set(int(n[0]+(frame-1)%max(1,int(n[1]-n[0]))));dg=LAB.view_layers[0].depsgraph;me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(o.matrix_world)
 if not board:
  import bmesh
  g=o.vertex_groups['board'].index;bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group==g and w.weight>.5 for w in v.groups)],context='VERTS');bm.to_mesh(me);bm.free()
 _cr[k]=me;return me
def deal(p,q):
 """The rule from the crowd README: skip the looks of the four nearest, take the rarest one left"""
 near={l for _,l in sorted(_near,key=lambda a:(a[0]-p).length_squared)[:4]};cnt={l:sum(1 for _,x in _near if x==l) for l in LOOKS};c=min([l for l in LOOKS if l not in near] or LOOKS,key=lambda l:(cnt[l],q.random()));_near.append((p.copy(),c));return c
def crowd(n,holes=(),HERO=(),near=6,far=60,width=6.4,seed=4,skip=None,pose=None,start=(0,0,3.6)):
 # pose(p, m, s) -> (clip, frame, heading or None) puts them into another clip, without boards
 q=random.Random(seed);pl=[(0,0,3.6)]+list(holes);k=0
 for i in range(9000):
  if k>=n:break
  m=near+(far-near)*q.random()**.8;s_=q.uniform(-1,1)*(width+.07*m);big=q.random()<.05;r_=1.3 if big else .62
  if pose:big=False;r_=pose.__dict__.get('room',.62)
  if any(math.hypot(m-a,s_-b)<r_+c for a,b,c in pl):continue
  p,an=road(m,s_)
  if hides(p+Z*1,HERO) or (skip and skip(p)):continue
  pl.append((m,s_,r_));w=face_(an)+q.uniform(-.3,.3)
  if pose:
   c_,f_,h_=pose(p,m,s_);far_=(p-CAM).length;place(look(deal(p,q),c_,f_,0 if far_<22 else 1 if far_<40 else 2,False),Matrix.Translation(p)@Matrix.Rotation(w if h_ is None else h_,4,'Z'));k+=1;continue
  if big:surfer(p,w,True,q.choice((1,5,10,15,19)))
  else:place(look(deal(p,q),'Run',1+3*q.randrange(8),0 if m<16 else 1 if m<34 else 2),Matrix.Translation(p)@Matrix.Rotation(w,4,'Z'))
  k+=1
 print('OUT crowd',k,flush=True)
_kq=random.Random(77)
def kid(M,clip,f,extra=None):
 l=deal(M.translation,_kq);far=(M.translation-CAM).length;r=[place(look(l,clip,f,0 if far<22 else 1,False),M)]
 if extra:r.append(place(still(SS,extra,clip,f),M@Matrix.Translation(Z*{'june':.08,'bo':.10,'coco':.06,'finn':.05}.get(l,0))))
 return r
def bone_at(f,rig,clip,frame,bone):
 # where a bone has carried its surroundings, relative to the root of the piece
 L=lib(f);a=L[rig]
 for t_ in a.animation_data.nla_tracks:t_.mute=t_.name!=clip
 LAB.frame_set(frame);e=a.evaluated_get(LAB.view_layers[0].depsgraph);r=e.data.bones[bone];return e.pose.bones[bone].matrix@r.matrix_local.inverted(),r.head_local.copy()
def lay(p,yaw_dir,reach=4.):
 # stands at p, -Y towards yaw_dir, tilted with the ground
 d=V((yaw_dir.x,yaw_dir.y,0)).normalized();s_=(height(*(p+d*reach).xy)-height(*(p-d*reach).xy))/(2*reach);y=-(d+Z*s_).normalized();x=y.cross(Z).normalized();return Matrix.Translation(p)@Matrix((x,y,x.cross(y))).transposed().to_4x4()
def views(name,lens=26,ex=-.35,high=38):
 C={'x':(name,CAM,TGT,lens,ex),'above':(name+'-from-above',HI+Z*high+d2*24,HI,30,ex)};w=SC.split('-')[-1];shots(list(C.values()) if w=='all' else [C['above' if w=='above' else 'x']])
exec(open(ROOT_+'/source/scene_%s.py'%SC.rsplit('-',1)[0].replace('-','_') if SC.endswith(('-all','-above')) else ROOT_+'/source/scene_%s.py'%SC.replace('-','_'),encoding='utf8').read())
