# shot.py <scene> [percent] [samples] [out]: action pictures on the real coast map, from last-weapons/source/shot.py. The map file is only read.
# shot.py <scene> scene puts the scene together, and draft.py <scene> draws one quick picture of it.
import os,time;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
ART=os.path.dirname(ROOT);D=bpy.data;NAME=ARGS[0];PCT=int(ARGS[1]) if len(ARGS)>1 and ARGS[1].isdigit() else 40;SPP=int(ARGS[2]) if len(ARGS)>2 else 12;OUT=ROOT+'/'+(ARGS[3] if len(ARGS)>3 else 'work')
SCENE=open(SRC+'/shots/%s.py'%NAME).read();PL=[int(x) for x in SCENE.split('PLACE ')[1].split()[:2]];CUT=ROOT+'/work/place_%d_%d.blend'%tuple(PL)
if not os.path.exists(CUT):
 # a light working copy of this stretch of road: far undergrowth and far small things go, textures stay
 bpy.ops.wm.open_mainfile(filepath=ART+'/map-coast/map-coast.blend',load_ui=False);q=D.objects['SurferPath_0%d'%PL[0]].data.splines[0].points[PL[1]].co.to_3d()
 gone=[]
 for o in D.objects:
  if o.type!='MESH':continue
  c=sum((o.matrix_world@V(k) for k in o.bound_box),V((0,0,0)))/8;r=max(o.dimensions)/2;l=(c-q).xy.length-r
  if l>(48 if r<1.2 else 75 if r<2.5 else 150 if r<8 else 400):gone.append(o)
 print('RESULT cut',len(gone),'of',len(D.objects));D.batch_remove(gone);D.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=CUT,compress=False)
else:bpy.ops.wm.open_mainfile(filepath=CUT,load_ui=False)
S=bpy.context.scene;T0=time.time();S.render.fps=24;ran=random.Random(7);U=ran.uniform
materials();collection('Shot');ACT=COL;GR=D.objects['Sunbreak • ground']
def height(x,y):ok,p,n,i=GR.ray_cast(V((x,y,90)),V((0,0,-1)));return p.z if ok else 0
def on(p,dz=0):return V((p[0],p[1],height(p[0],p[1])+dz))
def tilt(x,y,k=1):
 # turn that lays something flat on the slope here
 e=.8;n=V((height(x-e,y)-height(x+e,y),height(x,y-e)-height(x,y+e),2*e)).normalized();return Z.rotation_difference(Z.lerp(n,k)).to_matrix().to_4x4()
def road(k,i,side=0):
 q=[p.co.to_3d() for p in D.objects['SurferPath_0%d'%k].data.splines[0].points];p=q[i];d=q[min(i+4,len(q)-1)]-q[max(i-4,0)];d.z=0;d.normalize();return on(p+V((d.y,-d.x,0))*side),d,V((d.y,-d.x,0))
def prune(c,r):D.batch_remove([o for k in D.collections if k.name.startswith('05 |') for o in k.objects if (o.location.xy-V(c).xy).length>r])
def yaw(d):return degrees(atan2(d.y,d.x))+90   # models look along -Y
def bring(path,names=lambda n:True):
 with D.libraries.load(path) as (a,b):b.objects=[n for n in a.objects if names(n)]
 c=D.collections.new('src');S.collection.children.link(c);o=[x for x in b.objects if x]
 for x in o:c.objects.link(x)
 return c,o
def still(obs,clipname=None,f=1,root=None):
 # frozen meshes of a posed piece, relative to its root
 for o in obs:
  if o.animation_data:
   for t in o.animation_data.nla_tracks:t.mute=t.name!=clipname
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();inv=root.matrix_world.inverted() if root else I4;R_=[]
 for o in obs:
  if o.type=='MESH' and not o.hide_render:e=o.evaluated_get(dg);m=D.meshes.new_from_object(e,depsgraph=dg);m.transform(inv@e.matrix_world);R_.append(m)
 return R_
def put(ms,M):
 out=[]
 for m in ms:o=D.objects.new(m.name,m);ACT.objects.link(o);o.matrix_world=M;out.append(o)
 return out
def drop(c):D.batch_remove(list(c.objects));D.collections.remove(c)
WP={}
def weapon(file):
 c,o=bring(ROOT+'/%s.blend'%file,lambda n:not n.startswith(('Key','Rim','Fill','Spot_','CarSpots')) and '_LOD' not in n);WP[file]=o;c.hide_render=True;return {x.name.split('.')[0]:x for x in o}
def piece(r,clipname=None,f=1):return still(list(r.children_recursive),clipname,f,r)
# ---- cast
LOOKS=('kip','coco','finn','luna','bo','june')
class Any(dict):
 # one of the six looks every time it is asked, never the same twice in a row
 last=None
 def __getitem__(s,k):
  v=dict.__getitem__(s,k)
  if len(v)<2:return v[0]
  i=ran.choice([j for j in range(len(v)) if j!=Any.last]);Any.last=i;return v[i]
def acts_from(clips,kind):
 # the clips of more-weapons and of this folder, by name
 r={}
 for f in(ART+'/more-weapons/%s-actions.blend'%{'surfer':'surfer','breaker':'breaker'}[kind],ROOT+'/%s-last.blend'%kind):
  with D.libraries.load(f) as (a,b):b.actions=[n for n in a.actions if n in {k for k,_ in clips} and n not in r]
  r.update({x.name.split('.')[0]:x for x in b.actions if x})
 return r
def mixed(clips,marches,near=True):
 # the mixed crowd with my loops, or running with their boards
 c,o=bring(ART+'/surfers/crowd/surfer-crowd.blend',lambda n:'LOD' not in n or n.endswith('_LOD0'));arm=next(x for x in o if x.type=='ARMATURE')
 with D.libraries.load(ART+'/surfers/crowd/surfer-crowd.blend') as (a,b):b.actions=['Run']
 run=b.actions[0]
 acts=acts_from(clips,'surfer');ob={l:next(x for x in o if x.name.startswith('surfer-%s_LOD0'%l)) for l in LOOKS}
 for x in ob.values():x.hide_render=False;x.hide_viewport=False;x.hide_set(False)
 if not arm.animation_data:arm.animation_data_create()
 def pose_(act,f,board):
  for q in arm.pose.bones:q.matrix_basis=I4.copy()
  arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0];S.frame_set(f);arm.pose.bones['board'].scale=(1,)*3 if board else (.0001,)*3;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return [[D.meshes.new_from_object(ob[l].evaluated_get(dg),depsgraph=dg)] for l in LOOKS]
 K=[m for f in marches for m in pose_(run,f,True)];A=Any()
 for k in clips:A[k]=pose_(acts[k[0]],k[1],False);ANK[k]=arm.pose.bones['foot.R'].head.copy()
 drop(c);return K,A
def surfers(clips=(),marches=(1,5,9,13,17),big=(1,8,15,22)):
 # walking crowds, tower breakers and the reaction clips from surfer-actions.blend
 global KIDS,BIG,ACTS
 def walk(n,fr):
  c,o=bring(ART+'/surfers/%s.blend'%n);r=[]
  for f in fr:
   S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();r.append([D.meshes.new_from_object(x.evaluated_get(dg),depsgraph=dg) for x in o if x.type=='MESH'])
  drop(c);return r
 global BOARD
 c,o=bring(ART+'/surfers/surfer.blend',lambda n:n.startswith('Riptide'));BOARD=D.meshes.new_from_object(o[0]) if o else None;drop(c)
 BIG=walk('tower-breaker',big) if big else []
 if os.path.exists(ART+'/surfers/crowd/surfer-crowd.blend') and not globals().get('OLD_CROWD'):KIDS,ACTS=mixed(clips,(1,5,10,14));return
 KIDS=walk('surfer',marches);ACTS=Any()
 if clips:
  c,o=bring(ROOT+'/surfer-actions.blend',lambda n:'Studio' not in n and n not in('Key','Rim','Fill'));arm=next(x for x in o if x.type=='ARMATURE');o=[x for x in o if x==arm or x.parent==arm]
  for n,f in clips:ACTS[n,f]=[still(o,n,f)]
  drop(c)
ANK={}
def breakers(clips):
 c,o=bring(ROOT+'/breaker-last.blend',lambda n:n not in('Key','Rim','Fill'));arm=next(x for x in o if x.type=='ARMATURE');o=[x for x in o if x==arm or x.parent==arm];A_=acts_from(clips,'breaker')
 for n,f in clips:
  for q in arm.pose.bones:q.matrix_basis=I4.copy()
  arm.animation_data.use_nla=False;arm.animation_data.action=A_[n];arm.animation_data.action_slot=A_[n].slots[0];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ACTS[n,f]=[[D.meshes.new_from_object(x.evaluated_get(dg),depsgraph=dg) for x in o if x.type=='MESH' and not x.hide_render]]
 drop(c)
def walker(p,ang,big=False):put(ran.choice(BIG if big else KIDS),Matrix.Translation(on(p))@T(r=(0,0,ang)))
def crowd(c,d,n,wide,long,keep=lambda p:True,gap=.85,bigs=.06,look=None):
 n_=V((d.y,-d.x,0));pl=[]
 for i in range(n*12):
  if len(pl)>=n:break
  p=V(c)+n_*U(-1,1)*wide+d*U(0,1)*long;big=U(0,1)<bigs;m=1.45 if big else gap
  if not keep(p) or any((p-q).xy.length<m*.5+k*.5 for q,k in pl):continue
  pl.append((p,m));walker(p,(yaw(V(look)-p) if look else yaw(-d))+U(-14,14),big)
def driver_in(car):
 # Nana Nitro in her seat
 c,o=bring(ART+'/drivers/nana-nitro/nana-nitro.blend');r=next(x for x in o if x.type=='ARMATURE')
 with D.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (a,b):b.actions=[n for n in a.actions if car in n]
 r.animation_data.use_nla=False;r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ms=[]
 for x in o:
  if x.type=='MESH':e=x.evaluated_get(dg);m=D.meshes.new_from_object(e,depsgraph=dg);m.transform(e.matrix_world);ms.append(m)
 drop(c);return ms
def motorbike(p,ang,parts=()):
 M=Matrix.Translation(on(p))@tilt(p[0],p[1])@T(r=(0,0,ang));c,o=bring(ART+'/motorcycle/motorcycle.blend');put(still([x for x in o if x.type=='MESH']),M);drop(c)
 for ms,L in parts:put(ms,M@L)
def buggy(p,ang,pitch=0,roll=0,parts=(),z=0):
 # parts: (frozen meshes, place matrix)
 with D.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.collections=['HERO BUGGY']
 b.collections[0].hide_render=False;b.collections[0].hide_viewport=False
 o=D.objects.new('Buggy',None);ACT.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=b.collections[0];M=Matrix.Translation(on(p,z))@tilt(p[0],p[1],0 if z>.5 else 1)@T(r=(0,0,ang))@T(r=(pitch,roll,0));o.matrix_world=M
 put(driver_in('Seated'),M)
 for ms,L in parts:put(ms,M@L)
 return M
def spot(q):p,a,w=q;return T(p,(0,0,a) if not isinstance(a,tuple) else a)
def camera(p,t,lens,exposure=None):
 c=D.cameras.new('shot');o=D.objects.new('shot',c);ACT.objects.link(o);S.camera=o;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=3000
 if exposure is not None:S.view_settings.exposure=exposure
def cull():
 # drop small things behind or beside the camera
 bpy.context.view_layer.update();M=S.camera.matrix_world.inverted();w=18/S.camera.data.lens*1.25;g=[]
 for o in D.objects:
  if o.type!='MESH' or o.hide_render or ACT in o.users_collection or o.name not in S.objects:continue
  c=M@(sum((o.matrix_world@V(k) for k in o.bound_box),V((0,0,0)))/8);r=max(o.dimensions)*.75
  if r<20 and (c.z>r+6 or abs(c.x)>w*max(0,-c.z)+r+5):g.append(o)
 D.batch_remove(g);print('RESULT culled',len(g),'left',len(D.objects),'tris',sum(len(m.polygons) for m in D.meshes if m.users),'t %.0f'%(time.time()-T0))
def tracks(P,w=.98):
 # two dark tyre marks along a path
 b=B()
 for s_ in(-1,1):
  q=[]
  for i,p in enumerate(P):
   e=(V(P[min(i+1,len(P)-1)])-V(P[max(i-1,0)])).normalized();q.append(on(V(p)+V((-e.y,e.x,0))*s_*w,.012))
  b.tube(q,[(.15,.01)]*len(q),'dust',6,up=Z)
 b.make('Tracks')
def render(tag=''):
 cull();S.cycles.texture_limit_render='512';S.cycles.texture_limit='512'
 if 'scene' in ARGS:
  # only put the scene together. draft.py draws it, so the short part can run alone
  S.render.resolution_x=1600;S.render.resolution_y=1000;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/scene_%s.blend'%NAME,compress=False);return
 gpu();S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.use_adaptive_sampling=True;S.render.use_persistent_data=False;S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=PCT;S.render.image_settings.file_format='PNG';S.render.filepath=OUT+'/'+NAME+tag+'.png';os.makedirs(OUT,exist_ok=True);bpy.ops.render.render(write_still=True)
def dust(pts,r,sw='dust',n=5):
 b=B()
 for p in pts:
  for i in range(n):q=r*U(.35,.9);b.ball(V(p)+V((U(-1,1),U(-1,1),U(0,.8)))*r,(q,q,q*.85),sw,9,6)
 b.make('Dust')
# ---- the new ones, frozen in a frame of a clip
def cast(file,names,clip_,f,where=ROOT):
 with D.libraries.load(where+'/%s.blend'%file) as (a,b):b.objects=[n for n in a.objects if n in names or n in('surfer-crowd','surfer-desert')];b.actions=[n for n in a.actions if n==clip_]
 act=b.actions[0] if b.actions else RUN_;c=D.collections.new('cast');S.collection.children.link(c);o=[x for x in b.objects if x];[c.objects.link(x) for x in o];arm=next(x for x in o if x.type=='ARMATURE')
 if not arm.animation_data:arm.animation_data_create()
 arm.animation_data.use_nla=False;arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0];r=[]
 for q in (f if isinstance(f,(list,tuple)) else [f]):
  S.frame_set(q);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ms={}
  for x in o:
   if x.type=='MESH' and x.name.split('.')[0] in names:x.hide_render=False;x.hide_viewport=False;x.hide_set(False);ms[x.name.split('.')[0]]=D.meshes.new_from_object(x.evaluated_get(dg),depsgraph=dg)
  k=arm.pose.bones['chest'];r.append((ms,k.matrix@k.bone.matrix_local.inverted()))
 drop(c);return r if isinstance(f,(list,tuple)) else r[0]
def chest_(clip_,f):
 with D.libraries.load(ROOT+'/leader-chest.blend') as (a,b):b.objects=[n for n in a.objects if n in('LootBox_Rig','Chest_LOD0','Chest_Shades_LOD0')]
 c=D.collections.new('cast');S.collection.children.link(c);o=[x for x in b.objects if x];[c.objects.link(x) for x in o];r=next(x for x in o if x.type=='ARMATURE');[setattr(t,'mute',t.name!=clip_) for t in r.animation_data.nla_tracks];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ms=[]
 for x in o:
  if x.type=='MESH':x.hide_render=False;x.hide_viewport=False;x.hide_set(False);ms.append(D.meshes.new_from_object(x.evaluated_get(dg),depsgraph=dg))
 drop(c);return ms
CH_AT=(0,.62,1.60)
with D.libraries.load(ART+'/surfers/crowd/surfer-crowd.blend') as (a,b):b.actions=['Run']
RUN_=b.actions[0]
exec(SCENE)
