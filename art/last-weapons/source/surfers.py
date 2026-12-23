# What the last four weapons do to a surfer: extra clips on his own skeleton. surfers.py save [clips to look at] -> surfer-last.blend + .glb
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
ART=os.path.dirname(ROOT)
def world_turn(arm,tag,R3):
 p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3()@q.bone.matrix_local.to_3x3().transposed() if q else Matrix.Identity(3);p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();bpy.context.view_layer.update()
def bone_to(arm,tag,d,R0):b=arm.pose.bones[tag].bone;world_turn(arm,tag,(R0@(b.tail_local-b.head_local)).rotation_difference(R0@V(d)).to_matrix()@R0)
def pose(arm,body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=None,fa=None,th=None,ca=None,foot=((0,0,0),(0,0,0)),hand=None):
 # body turns everything about the hips; limb directions are in the surfer's own space, right side first
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 R0=E3(*body);p=arm.pose.bones['pelvis'];p.location=p.bone.matrix_local.to_3x3().transposed()@V(at);world_turn(arm,'pelvis',R0);world_turn(arm,'spine',R0@E3(*spine));world_turn(arm,'chest',R0@E3(*chest));world_turn(arm,'head',R0@E3(*chest)@E3(*head))
 for k,sd in enumerate('RL'):
  for t,b in((ua,'upperarm.'),(fa,'forearm.'),(th,'thigh.'),(ca,'calf.')):
   if t:bone_to(arm,b+sd,t[k],R0)
  if hand:world_turn(arm,'hand.'+sd,(R0@V(hand[k])).to_track_quat('Z','Y').to_matrix() if 0 else R0@E3(*hand[k]))
  world_turn(arm,'foot.'+sd,R0@E3(*foot[k]))
def keyed(t,*K):
 # smooth between poses. K: (time, dict of pose arguments). Nested tuples are blended number by number
 def mix_(a,b,u):return tuple(mix_(x,y,u) for x,y in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*u
 if t<=K[0][0]:return K[0][1]
 for (a,p),(b,q) in zip(K,K[1:]):
  if t<=b:u=smoothstep(a,b,t);return {k:mix_(p[k],q[k],u) for k in p}
 return K[-1][1]
# ---- sunscreen slick
UP=dict(body=(6,0,0),at=(0,0,0),spine=(0,0,0),chest=(4,0,0),head=(-6,0,0),ua=((-.55,-.30,-.75),(.55,.30,-.75)),fa=((-.30,-.80,-.30),(.30,-.10,-.90)),th=((-.12,-.55,-.85),(.12,.30,-.95)),ca=((-.04,.30,-.95),(.04,.62,-.78)),foot=((0,0,0),(20,0,0)))
def slip(arm,f):
 # one step too many: feet out, a moment of silence in the air, and then the seat of the shorts. Plays once, then Surfer_Slide
 t=f-1
 air=dict(body=(-72,0,0),at=(0,-.10,.42),spine=(-4,0,0),chest=(10,0,0),head=(34,0,0),ua=((-.90,.05,.45),(.90,.05,.45)),fa=((-.75,-.15,.70),(.75,-.15,.70)),th=((-.30,-.30,-.90),(.30,.05,-.98)),ca=((-.12,.05,-.98),(.12,.25,-.94)),foot=((-20,0,-20),(-20,0,20)))
 go=dict(UP,body=(-34,0,0),at=(0,-.10,.10),head=(12,0,0),ua=((-.85,-.20,.30),(.85,.10,.40)),fa=((-.60,-.60,.55),(.60,-.40,.70)),th=((-.18,-.88,-.42),(.18,-.62,-.76)),ca=((-.08,-.62,-.78),(.08,-.20,-.97)),foot=((-22,0,-10),(-10,0,10)))
 sit=dict(body=(-26,0,0),at=(0,-.10,-.52),spine=(6,0,0),chest=(14,0,0),head=(-6,0,0),ua=((-.55,.55,-.62),(.55,.55,-.62)),fa=((-.30,.20,-.92),(.30,.20,-.92)),th=((-.42,-.88,-.10),(.42,-.88,-.10)),ca=((-.22,-.95,.05),(.22,-.95,.05)),foot=((-60,0,-20),(-60,0,20)))
 up=dict(sit,at=(0,-.12,-.36),head=(14,0,0),ua=((-.80,.10,.20),(.80,.10,.20)),fa=((-.60,-.30,.60),(.60,-.30,.60)))
 pose(arm,**keyed(t,(0,UP),(4,go),(9,air),(14,sit),(17,up),(21,sit),(24,sit)))
def slide(arm,f):
 # like a penguin: on his belly, arms back, chin up, enjoying it far too much. Head first towards -Y. The game may spin him
 a=tau*(f-1)/24;q=sin(a);j=sin(4*a)
 pose(arm,(84+2*q,6*q,5*sin(a+1)),(0,0,0),(-10,0,0),(-16+2*j,0,5*q),(-58+4*j,0,12*q),ua=((-.72,.10+.06*j,-.66),(.72,.10-.06*j,-.66)),fa=((-.60,.30+.10*j,-.72),(.60,.30-.10*j,-.72)),th=((-.30-.10*q,.16,-.94),(.30-.10*q,.16,-.94)),ca=((-.26,.42+.40*sin(2*a),-.80),(.26,.42-.40*sin(2*a),-.80)),foot=((55,0,0),(55,0,0)))
def skate(arm,f):
 # still standing, nobody knows why. The feet run, the arms fly, and he goes nowhere
 a=tau*(f-1)/16;c=cos;s=sin;w=s(a/1)
 pose(arm,(-10+16*s(a),9*c(a),8*s(2*a)),(.06*w,.05*c(a),-.13+.04*s(2*a)),(6*s(a+1),0,0),(8*s(a+1.4),0,10*w),(-8*s(a),8*c(a),0),
  ua=((-.72,-.62*c(2*a),.72*s(2*a)),(.72,.62*c(2*a),.72*s(2*a+pi*.8))),fa=((-.62,-.70*c(2*a-.6),.70*s(2*a-.6)),(.62,.70*c(2*a-.6),.70*s(2*a+pi*.8-.6))),
  th=((-.36,-.72*s(2*a),-.70),(.36,.72*s(2*a),-.70)),ca=((-.20,.30-.55*s(2*a-.9),-.84),(.20,.30+.55*s(2*a-.9),-.84)),foot=((20*c(2*a),0,-14),(-20*c(2*a),0,14)))
# ---- lightning link
def zapped(arm,f):
 # everything straight out, and it shakes. Swap with the X-ray body every two frames
 a=tau*(f-1)/12;j=sin(6*a);k=cos(6*a);q=sin(a)
 pose(arm,(-6+2*j,3*k,4*j),(.015*j,0,.0),(-6,0,0),(-8,0,3*k),(-10+3*k,5*j,0),ua=((-.90,-.12+.05*j,.36+.10*q),(.90,-.12-.05*j,.36-.10*q)),fa=((-.82,-.14-.08*k,.55),(.82,-.14+.08*k,.55)),hand=((0,-20+14*j,0),(0,20+14*j,0)),
  th=((-.58,-.10+.05*k,-.80),(.58,-.10-.05*k,-.80)),ca=((-.50,.05,-.86),(.50,.05,-.86)),foot=((26,0,-20),(26,0,20)))
def frazzled(arm,f):
 # afterwards: stands there, smokes a little, sways, one last twitch. Plays once
 t=f-1;w=sin(t*.35)*max(0,1-t/30);tw=sin(t*3)*(1 if 17<t<21 else 0)
 pose(arm,(4,6*w+3*tw,4*w),(.02*w,0,-.03),(6,4*w,0),(10,4*w,0),(12,8*w,6*tw),ua=((-.42,-.10,-.90),(.42,-.10,-.90+.3*abs(tw))),fa=((-.30,-.30,-.90),(.34+.3*tw,-.34,-.86+.5*abs(tw))),th=((-.10,-.22,-.96),(.10,-.22,-.96)),ca=((-.10,.26,-.95),(.10,.26,-.95)),foot=((0,0,14),(0,0,-14)))
# ---- ghost cars
def spooked(arm,f):
 # jumps, hangs in the air with everything stretched out, lands with knocking knees and both hands at his mouth. Loops until the ghost is past
 t=(f-1)%32;j=sin(t*2.2)
 air=dict(body=(-10,0,0),at=(0,0,.0),spine=(-6,0,0),chest=(-10,0,0),head=(-14,0,0),ua=((-.72,-.10,.76),(.72,-.10,.76)),fa=((-.50,-.10,.92),(.50,-.10,.92)),hand=((0,115,0),(0,-115,0)),th=((-.72,-.10,-.62),(.72,-.10,-.62)),ca=((-.62,.10,-.72),(.62,.10,-.72)),foot=((30,0,-26),(30,0,26)))
 cow=dict(body=(12,0,0),at=(0,0,-.10),spine=(8,0,0),chest=(12,0,0),head=(-12,0,0),ua=((-.74,-.42,-.42),(.74,-.42,-.42)),fa=((.16,-.30,.94),(-.16,-.30,.94)),hand=((0,115,0),(0,-115,0)),th=((.10,-.46,-.88),(-.10,-.46,-.88)),ca=((-.22,.48,-.84),(.22,.48,-.84)),foot=((6,0,16),(6,0,-16)))
 k=keyed(t,(0,cow),(3,dict(cow,at=(0,0,-.22))),(7,air),(12,air),(17,cow),(32,cow))
 if t>16 or t<2:k=dict(k,th=((.10+.07*j,-.46,-.88),(-.10+.07*j,-.46,-.88)),ca=((-.22-.07*j,.48,-.84),(.22-.07*j,.48,-.84)),head=(-12,0,4*j))
 pose(arm,**k)
def scare(f):t=(f-1)%32;return .55*max(0,sin(pi*(t-3)/13)) if 3<t<16 else 0
# ---- roof tower
def aww(arm,f):
 # it has booties. Hands folded at one cheek, one foot up, sways
 a=tau*(f-1)/48;q=sin(a);j=.5+.5*sin(2*a)
 pose(arm,(-2,8*q,6*q),(.05*q,0,-.02),(2,-5*q,0),(4,-6*q,4*q),(6,14*q,10+5*q),ua=((-.46,-.72,-.30),(.42,-.74,-.30)),fa=((.66,-.44,.56),(-.30,-.52,.76)),hand=((0,100,0),(0,-120,0)),
  th=((-.12,-.16,-.97),(.12,-.10,-.98)),ca=((-.02,.16,-.98),(.10,.95*max(0,q)+.10,-.90+.75*max(0,q))),foot=((0,0,-6),(50*max(0,q),0,6)))
def xray(arm,kin,name,snack):
 # his skeleton on a black body. The body is his own shape, made simple. snack(b, belly) puts his last meal inside
 kin=[o for o in kin if 'oard' not in o.name];dg=bpy.context.evaluated_depsgraph_get();J={b.name:(b.head_local.copy(),b.tail_local.copy()) for b in arm.data.bones};P={}
 for o in kin:
  g={v.index:v.name for v in o.vertex_groups}
  for v in o.data.vertices:
   if v.groups:k=max(v.groups,key=lambda a:a.weight);P.setdefault(g[k.group],[]).append(arm.matrix_world.inverted()@o.matrix_world@v.co)
 me=[]
 for o in kin:
  c=o.copy();c.data=o.data.copy();c.name='x';bpy.context.scene.collection.objects.link(c);me.append(c)
 body=max(me,key=lambda o:len(o.data.polygons));[bpy.data.objects.remove(o) for o in me if o!=body]
 bpy.context.view_layer.objects.active=body;[body.modifiers.remove(m) for m in list(body.modifiers) if m.type!='ARMATURE'];d=body.modifiers.new('d','DECIMATE');d.ratio=min(1,2600/tris(body));d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
 body.name=name+'_Body';m=body.data;m.materials.clear();m.materials.append(MAT['paint']);m.polygons.foreach_set('material_index',[0]*len(m.polygons));x,y,w,h=REG['xblack'];u=((x+w/2)/2048,1-(y+h*.5)/2048);[m.uv_layers.remove(l) for l in list(m.uv_layers)[1:]];m.uv_layers[0].data.foreach_set('uv',u*len(m.loops));m.uv_layers[0].name='UVMap'
 for v in m.vertices:v.co-=v.normal*.010
 b=B();b.mat='glow'
 def depth(n,p,wd):
  # how far the body reaches to the front and to the back around p
  q=[a.y for k in n for a in P.get(k,()) if abs(a.x-p.x)<wd and abs(a.z-p.z)<wd*1.3];return (min(q),max(q)) if q else (p.y-.05,p.y+.05)
 def strip(n,A_,B_,r,near):
  # one long bone, thick enough to show in front and behind
  b.bone=n;pts=[];rr=[]
  for t in(0,.10,.22,.5,.78,.90,1):p=A_.lerp(B_,t);f0,f1=depth(near,p,r*2.6);c=V((p.x,(f0+f1)/2,p.z));pts.append(c);rr.append((r*(1.0 if t in(.22,.5,.78) else 1.75 if t in(0,1) else 1.6),(f1-f0)/2+.016))
  b.tube(pts,rr,'bone',8,up=Y,ends=False)
 H=J['head'][0];sz=(max(p.z for p in P['head'])-min(p.z for p in P['head']))/.75
 for s in 'RL':
  for n,r in(('upperarm.',.030),('forearm.',.027),('thigh.',.036),('calf.',.032)):A_,B_=J[n+s];strip(n+s,A_.lerp(B_,.10),A_.lerp(B_,.90),r*sz,(n+s,))
 b.bone='spine';A_,B_=J['pelvis'][0],J['neck'][0];near=('pelvis','spine','chest')
 for i in range(6):p=A_.lerp(B_,.12+.15*i);f0,f1=depth(near,p,.10*sz);b.bone='pelvis' if i<1 else 'spine' if i<3 else 'chest';b.box((.075*sz,f1-f0+.034,.050*sz),'bone',.012,T((p.x,(f0+f1)/2,p.z)),1)
 for i in range(3):
  p=A_.lerp(B_,.55+.15*i);b.bone='chest'
  q=[a for k in near for a in P.get(k,()) if abs(a.z-p.z)<.05*sz];x1=max(abs(a.x) for a in q)*.90;f0,f1=min(a.y for a in q),max(a.y for a in q);cy=(f0+f1)/2;b.tube([(x1*cos(t),cy+((f1-f0)/2+.014)*sin(t),p.z-.035*sz*abs(cos(t))) for t in(tau*k/20 for k in range(20))],.019*sz,'bone',5,up=Z,closed=True)
 b.bone='pelvis';p=A_;q=[a for a in P['pelvis']];x1=max(abs(a.x) for a in q)*.72;f0,f1=min(a.y for a in q),max(a.y for a in q);b.tube([(x1*cos(t),(f0+f1)/2+((f1-f0)/2+.014)*sin(t),p.z+.05*sz*abs(cos(t))) for t in(tau*k/18 for k in range(18))],.034*sz,'bone',6,up=Z,closed=True)
 # skull in front and behind, wide awake
 hd=P['head'];z0,z1=min(a.z for a in hd),max(a.z for a in hd);xm=max(abs(a.x) for a in hd);yf,yb=min(a.y for a in hd),max(a.y for a in hd);c=V((0,(yf+yb)/2,z0+(z1-z0)*.46));b.bone='head';rx,rz=xm*.66,(z1-z0)*.36
 b.ball(c+V((0,0,.02)),(rx,(yb-yf)/2+.022,rz),'bone',18,10);b.box((rx*1.05,(yb-yf)*.80,rz*.42),'bone',.03,T(c+V((0,-(yb-yf)*.095,-rz*.92))),2)
 yy=lambda x,z:c.y-((yb-yf)/2+.022)*sqrt(max(.05,1-(x/rx)**2-((z-c.z-.02)/rz)**2))
 b.mat='paint'
 for s in(-1,1):x,z=s*rx*.42,c.z+.02+rz*.05;b.ball((x,yy(x,z)+.012,z),(rx*.27,.035,rz*.30),'xblack',12,6)
 z=c.z-rz*.42;b.prism([(0,.045*sz),(.035*sz,-.02*sz),(-.035*sz,-.02*sz)],.03,'xblack',None,0,T((0,yy(0,z)-.004,z))@frame(X,Z,-Y))
 for k in range(5):b.box((.010*sz,.02,rz*.36),'xblack',0,T(((k-2)*rx*.20,c.y-(yb-yf)*.497,c.z-rz*.92)),1)
 # last meal
 bl=[a for a in P['spine']+P['pelvis']];p=J['spine'][0].lerp(J['chest'][0],.45);fy=min(a.y for a in bl if abs(a.z-p.z)<.12);b.bone='spine';b.mat='glow';snack(b,V((.0,fy-.035,p.z)),sz);b.make(name+'_Bones',None,rig=arm,sharp=60)
 for o in bpy.data.objects:
  if o.name.startswith(name):o.hide_render=True
def goldfish(b,p,k):
 b.ball(p+V((-.02*k,0,0)),(.085*k,.035,.055*k),'orange',10,6);b.prism([(.05*k,0),(.125*k,.055*k),(.105*k,0),(.125*k,-.055*k)],.02,'orange',None,0,T(p)@frame(X,Z,-Y));b.ball(p+V((-.062*k,-.028,.012*k)),(.014*k,.010,.016*k),'ink',6,4)
def extra(arm):
 global COL
 materials();COL=bpy.context.scene.collection;xray(arm,[o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm],'XRay_Surfer',goldfish)
CLIPS={'Surfer_Slip':(25,slip,1),'Surfer_Slide':(25,slide,1),'Surfer_Skate':(17,skate,1),'Surfer_Zapped':(13,zapped,1),'Surfer_Frazzled':(31,frazzled,1),'Surfer_Spooked':(33,spooked,1),'Surfer_Aww':(49,aww,1)}
FILE='surfer-last';ONCE=('Surfer_Slip','Surfer_Frazzled');LOOPS=tuple(c for c in CLIPS if c not in ONCE);LIMIT={'Kip':12000};FREE=()
PRE='surf';MASTER='/surfers/surfer.blend';VIEW=2.6;MID=.9
def flight(f):return .62*max(0,sin(pi*(f-5)/8)) if 5<f<13 else .10*max(0,sin(pi*(f-15)/5)) if 15<f<20 else 0
# clips that touch the ground, and how high the lowest point is in each frame
GROUND={'Surfer_Slip':flight,'Surfer_Slide':lambda f:0,'Surfer_Skate':lambda f:.02*abs(sin(2*tau*(f-1)/16)),'Breaker_Pose':lambda f:0,'Surfer_Zapped':lambda f:.10+.03*abs(sin(tau*(f-1)/12)),'Surfer_Frazzled':lambda f:0,'Breaker_Blowdry':lambda f:0,'Surfer_Spooked':scare,'Breaker_CantSeeMe':lambda f:0,'Surfer_Aww':lambda f:0,'Breaker_Coochie':lambda f:0}
def lowest(arm):
 import numpy as np
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z=9
 for o in bpy.data.objects:
  if o.type=='MESH' and o.parent==arm:e=o.evaluated_get(dg);m=e.to_mesh();a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);z=min(z,float(a[2::3].min()));e.to_mesh_clear()
 return z
def grounded(arm,fn,n,f):
 fn(arm,f)
 if n in GROUND:p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,GROUND[n](f)-lowest(arm)))
def library():
 bpy.ops.wm.open_mainfile(filepath=ART+MASTER,load_ui=False);arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.animation_data_clear();[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('Riptide')]
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 im=next((i for i in bpy.data.images if i.name.startswith('face0')),None)
 if im:
  # the corrected mouth, with clear skin under the nose. surfers/surfer.blend still has the old one
  new=bpy.data.images.load(ART+'/surfers/crowd/source/maps/surfer-face.png');new.colorspace_settings.name=im.colorspace_settings.name;im.user_remap(new);bpy.data.images.remove(im);new.name='face0';new.pack()
 return arm
def save():
  arm=library();globals().get('extra',lambda a:0)(arm)
  for n,(k,fn,st_) in CLIPS.items():
   if arm.animation_data:
    for t in arm.animation_data.nla_tracks:t.mute=True   # or an earlier clip leaks into the first frame
   bpy.context.scene.frame_set(1);clip(arm,n,k,lambda f:grounded(arm,fn,n,f),st_)
  for p in arm.pose.bones:p.matrix_basis=I4.copy()
  for a in bpy.data.actions:a.use_fake_user=True
  play(next(iter(CLIPS)));bpy.context.scene.render.fps=24;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%FILE,compress=True)
  for t in arm.animation_data.nla_tracks:t.mute=False
  bpy.ops.object.select_all(action='DESELECT')
  for o in bpy.data.objects:
   if o.type in('MESH','ARMATURE') and (o==arm or o.parent==arm):o.select_set(True)
  bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%FILE,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_image_format='JPEG')
  # name clips to look at them: three frames of each go side by side into work/scene_look_<FILE>.blend, and draft.py draws that
  L=[n for n in CLIPS if n in ARGS[1:]]
  if not L:return
  kids=[o for o in bpy.data.objects if o.type=='MESH' and (o.parent==arm or o.find_armature()==arm) and not o.hide_render];out=[]
  for r,n in enumerate(L):
   play(n);k=CLIPS[n][0]
   for c,f in enumerate((1,k//4+1,k//2+1)):
    bpy.context.scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();i=r*3+c;M=Matrix.Translation(((i%6)*VIEW*.62,0,-(i//6)*VIEW*.80+(MID if n in FREE else 0)))@T(r=(8,0,0))@T(r=(0,0,-25))
    for o in kids:m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));m.transform(M@o.matrix_world);out.append(m)
  for o in list(bpy.data.objects):bpy.data.objects.remove(o)
  bpy.context.scene.world=bpy.data.worlds.new('w');collection('look');studio();S_=bpy.context.scene
  for m in out:COL.objects.link(bpy.data.objects.new('v',m))
  R_=(len(L)*3-1)//6+1;c=bpy.data.cameras.new('look');c.type='ORTHO';c.ortho_scale=VIEW*3.75;o=bpy.data.objects.new('look',c);COL.objects.link(o);S_.camera=o;o.location=(VIEW*1.55,-40,MID-(R_-1)*VIEW*.40);o.rotation_euler=(pi/2,0,0);c.clip_end=200
  S_.render.resolution_x=1800;S_.render.resolution_y=int(1800*R_*.80/3.75);bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/scene_look_%s.blend'%FILE,compress=False)
if ARGS and ARGS[0]=='save' and 'BREAKERS' not in globals():save()
