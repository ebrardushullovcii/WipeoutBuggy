# What the super weapons do to a surfer: clips on the shared 20-bone skeleton and two extras skinned to it, so every look in the crowd can use them.
# surfers_super.py -> surfer-super.blend + .glb
import os,sys;D_=os.path.dirname(os.path.abspath(__file__));exec(open(D_+'/pinball.py',encoding='utf8').read())
_a=sys.argv;sys.argv=['x'];NS={'__file__':ART+'/more-weapons/source/surfers.py','__name__':'poses'};exec(open(ART+'/more-weapons/source/surfers.py',encoding='utf8').read(),NS);sys.argv=_a;pose=NS['pose'];s,c=sin,cos
bpy.ops.wm.open_mainfile(filepath=ART+'/surfers/surfer.blend',load_ui=False);arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.animation_data_clear();kip=next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
 if o not in(arm,kip):bpy.data.objects.remove(o,do_unlink=True)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
materials();new_mouth();S=bpy.context.scene;S.render.fps=30;COL=S.collection
def both(f,ph=0):return f(0),f(1)
def stuffed(f):
 # Pinball: inside a beach ball, only head, hands and feet stick out. Bounce the root, squash the suit
 a=tau*(f-1)/16;k=.42*s(a)
 pose(arm,(4*s(a),7*s(a),0),(0,0,.02),(0,0,0),(0,0,0),(-10+10*c(a),-8*s(a),0),ua=((-1,-.12,.10+k),(1,-.12,.10+k)),fa=((-1,-.2,.30+k*1.3),(1,-.2,.30+k*1.3)),
  th=((-.80,-.30+.35*s(a),-.55),(.80,-.30-.35*s(a),-.55)),ca=((-.72,-.15+.35*s(a-.6),-.62),(.72,-.15-.35*s(a-.6),-.62)),foot=((-20,0,-24),(-20,0,24)))
def stadium(f):
 # Tsunami: on the board, on the crest, joining in. Same beat as Flo
 t=(f-1)/24;up=keys(t,[(0,0),(.12,-.25),(.30,1.1),(.38,1),(.58,1),(.86,0),(1,0)]);w=tau*t;j=.10*s(4*w)*max(0,up)
 pose(arm,(6-8*up,7*s(w),0),(0,.02,-.22+.10*up),(6,0,0),(4-14*up,0,0),(-6-8*up,8*s(w),0),ua=((-.85+.35*up,-.15,-.35+1.25*up+j),(.85-.35*up,-.15,-.35+1.25*up-j)),fa=((-.80+.45*up,-.35,.05+.95*up+j*2),(.80-.45*up,-.35,.05+.95*up-j*2)),
  th=((-.82,-.42,-.45-.2*up),(.82,-.42,-.45-.2*up)),ca=((-.22,.18,-.95),(.22,.18,-.95)))
def swing(f):
 # Sharknado: got the empty seat. Sits in the life ring with both arms up, legs dangling. Hips on the ring
 w=tau*(f-1)/24;pose(arm,(-14+5*s(w),7*s(w+1),0),(0,.10,-.74),(-4,0,4*s(w)),(-8,0,5*s(w)),(-12+5*s(2*w),9*s(w),0),ua=((-.62,-.10+.12*s(2*w),.80),(.62,-.10-.12*s(2*w),.80)),fa=((-.42+.25*s(2*w),-.2,.90),(.42+.25*s(2*w),-.2,.90)),
  th=((-.30,-.95,-.10+.10*s(2*w)),(.30,-.95,-.10-.10*s(2*w))),ca=((-.12,-.30-.45*s(2*w),-.85),(.12,-.30+.45*s(2*w),-.85)),foot=((18,0,-8),(18,0,8)))
def shampoo(f):
 # Nuclear ducks: blown through the air, and quite relaxed about it. Both hands scrub the head, legs crossed
 w=tau*(f-1)/24;k=.16*s(4*w)
 pose(arm,(-30+4*s(w),8*s(w+.6),0),(0,.08,-.80+.03*s(2*w)),(10,0,3*s(w)),(8,0,4*s(2*w)),(4+4*s(4*w),9*s(2*w),0),ua=((-.90,-.18,.42+k*.5),(.90,-.18,.42-k*.5)),fa=((.50+k,-.10,.95),(-.50+k,-.10,.95)),
  th=((.10,-.80,-.52),(.16,-.92,-.22)),ca=((.18,-.30,-.90),(-.62,-.45+.10*s(2*w),-.50)),foot=((22,0,0),(26+12*s(2*w),0,18)))
def flamenco(f):
 # Fire tornado: he does not want to dance, his feet do. Stomps on every quarter, arms wind above the head
 # one arm up beside the head, the other curled in front of the hips, then the other way round
 w=tau*(f-1)/24;l,r=max(0,s(2*w)),max(0,-s(2*w));q=s(w);st=abs(s(2*w));mixv=lambda a,b_,t:tuple(x+(y-x)*t for x,y in zip(a,b_));u=.5+.5*max(-1,min(1,1.8*q))
 up=lambda sd:((sd*.88,-.02,.52),(sd*.10,-.14,1.0));lo=lambda sd:((sd*.88,-.18,-.42),(-sd*.30,-.92,-.10));A=lambda sd,t:tuple(mixv(x,y,t) for x,y in zip(lo(sd),up(sd)));R_,L_=A(-1,u),A(1,1-u)
 pose(arm,(0,-10*q,22*q),(0,0,-.05+.09*st),(-8,-5*q,8*q),(-14,-7*q,8*q),(-6,16*q,-18*q),ua=(R_[0],L_[0]),fa=(R_[1],L_[1]),
  hand=((0,16+26*s(4*w),0),(0,-16+26*s(4*w),0)),th=((-.16,-.10-1.1*r,-.95+.70*r),(.16,-.10-1.1*l,-.95+.70*l)),ca=((-.05,.10+.34*r,-1),(.05,.10+.34*l,-1)),foot=((-12*r,0,-16),(-12*l,0,16)))
def worm(f):
 # Dance floor: thinks the flopping fish is showing him a dance. Belly down, a wave from chin to toes. Head points along -Y
 w=tau*(f-1)/24;q=s(w);r=s(w-1.3);u=s(w-2.5)
 pose(arm,(88+23*r,0,0),(0,0,-.35+.24*max(0,-r)+.05),(-10-26*q,0,0),(-12-30*q,0,0),(-42-24*q,0,0),ua=((-.80,-.62,.10+.35*q),(.80,-.62,.10+.35*q)),fa=((-.30,-.78,.52-.30*q),(.30,-.78,.52-.30*q)),
  th=((-.20,.16-.66*r,-.95),(.20,.16-.66*r,-.95)),ca=((-.12,.40-.72*u,-.92),(.12,.40-.72*u,-.92)),foot=((52,0,0),(52,0,0)))
def dogride(f):
 # Kraken: found himself on the back of a galloping dog. One hand for the dog, one for the audience. Root where he sits
 w=tau*(f-1)/14;q=s(w)
 pose(arm,(-10+9*q,5*s(w+1),0),(0,.04,-.60+.09*abs(s(w/2))),(-6*q,0,4*q),(-8*q,0,5*q),(-8+9*s(w+.8),6*q,0),ua=((-.62,.10,.80),(.52,-.72,-.30)),fa=((-.30+.35*s(w*2),-.10,.95),(.10,-.88,-.35)),
  th=((-.86,-.42,-.22),(.86,-.42,-.22)),ca=((-.30,.12+.30*q,-.94),(.30,.12-.30*q,-.94)),foot=((14,0,-20),(14,0,20)))
def bassdrop(f):
 # Dance floor: thrown into the air by the drop and keeps the pose. Root at the middle of the body
 w=tau*(f-1)/24;q=s(w)
 pose(arm,(-8+5*q,12*s(w+1),14*q),(0,.03,-.80),(6,0,8+4*q),(6,0,8+4*q),(-6,-8,-14),ua=((-.62,-.12,.92),(.84,-.05,-.55)),fa=((-.50,-.14,1),(.72,-.20,-.70)),hand=((0,-14,0),(0,20,0)),
  th=((-.62,-.52,-.52+.10*q),(.66,-.10,-.78-.10*q)),ca=((-.10,.62,-.72),(.52,.28,-.86)),foot=((20,0,-10),(24,0,20)))
def grounded(fn):
 # lets the lowest point of his body touch the ground in every frame, no matter what the pose does
 def g(f):
  fn(f);bpy.context.view_layer.update();e=kip.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();z=min((e.matrix_world@v.co).z for v in m.vertices);e.to_mesh_clear();p=arm.pose.bones['pelvis'];p.location=p.location+p.bone.matrix_local.to_3x3().transposed()@V((0,0,-z))
 return g
CLIPS={'Surfer_Stuffed':(17,stuffed),'Surfer_StadiumWave':(25,stadium),'Surfer_SwingRide':(25,swing),'Surfer_Shampoo':(25,shampoo),'Surfer_Flamenco':(25,grounded(flamenco)),'Surfer_Worm':(25,grounded(worm)),'Surfer_DogRide':(15,dogride),'Surfer_BassDrop':(25,bassdrop)}
def suit(n,m,k,lite):
 b=B();b.bone='spine';C_=V((0,-.03,.72));R_=.60;col=('coral','cream','teal','yellow','cream','blue')
 b.ball(C_,R_,lambda i,j:'vcream' if i in(0,m-1) else 'v'+col[(j*6//n)%6],n,m,phase=.0)
 if not lite:
  for q in range(6):t=tau*q/6;b.tube([C_+V((sin(t)*cos(e),-cos(t)*cos(e),sin(e)))*R_*1.002 for e in [radians(a) for a in range(-66,67,22)]],.014,'navy',4)
  for s_ in(-1,1):a=V((s_*.62,-.06,.30));b.ring((0,0,0),.13,.035,'coral',10,4,M=aim(C_+a.normalized()*R_*.97,a));a=V((s_*.60,-.18,-.50));b.ring((0,0,0),.14,.035,'coral',10,4,M=aim(C_+a.normalized()*R_*.97,a))
 t=radians(30);d=V((sin(t)*.0,-1,0));b.disc(C_+d*R_*.985,d,.23,'star',14 if not lite else 8,bulge=.045);b.ring(C_+Z*R_*.95,.21,.05,'coral',14 if not lite else 8,5 if not lite else 3)
 return b.make(k,rig=arm,sharp=55)
def shampoo_hat(k,lite):
 # a heap of foam with a soap mohawk. Sits on top of any hair, well clear of the face
 b=B();b.bone='head';r_=random.Random(3);T0=V((0,-.02,1.86));n,l=(7,5) if not lite else (5,3)
 for i in range(16 if not lite else 6):a=2.4*i;q=.27*sqrt((i+.5)/(16 if not lite else 6));b.ball(T0+V((q*sin(a),-q*cos(a)*1.0,-.75*q*q-.02)),r_.uniform(.10,.15) if not lite else .17,'foam' if i%3 else 'soap',n,l)
 for i,(y,h) in enumerate(((-.17,.24),(-.05,.36),(.08,.38),(.20,.27))):b.tube([T0+V((0,y,.02)),T0+V((.02*(-1)**i,y+.03,h*.6)),T0+V((.03*(-1)**i,y+.09,h))],[.13,.10,.025],'foam' if i%2 else 'soap',7 if not lite else 5,sm=2 if not lite else 0,ends=True)
 if not lite:
  for i in range(7):a=i*2.1;b.ball(T0+V((.36*sin(a),.30*cos(a),.12+.09*i)),.035+.02*(i%3),'aqua' if i%2 else 'soap',6,4)
 return b.make(k,rig=arm,sharp=60)
suit(18,8,'Extra_BeachBall',0);suit(8,5,'Extra_BeachBall_LOD1',1);shampoo_hat('Extra_Shampoo',0);shampoo_hat('Extra_Shampoo_LOD1',1)
for n,(k,fn) in CLIPS.items():
 if arm.animation_data:
  for t in arm.animation_data.nla_tracks:t.mute=True   # or an earlier clip leaks into the first frame
 S.frame_set(1);clip(arm,n,k,fn,1)
rest(arm);ch=[o for o in bpy.data.objects if o.name.startswith('Extra')]
for o in ch:print('OUT',o.name,tris(o))
for o in ch:o.hide_render=True;o.hide_set(True)
for a in bpy.data.actions:a.use_fake_user=True
if not S.world:S.world=bpy.data.worlds.new('World')
S.world.use_nodes=True;l=bpy.data.lights.new('Key','SUN');l.energy=3.6;l.angle=.2;q=bpy.data.objects.new('Key',l);COL.objects.link(q);q.rotation_euler=(.8,0,-.6);l=bpy.data.lights.new('Rim','SUN');l.energy=2;q=bpy.data.objects.new('Rim',l);COL.objects.link(q);q.rotation_euler=(-1,0,.35)
bg=S.world.node_tree.nodes.get('Background')
if bg:bg.inputs[0].default_value=(.6,.78,1,1);bg.inputs[1].default_value=.6
arm.animation_data.nla_tracks[0].mute=False     # with every clip muted the file would open frozen
bpy.ops.file.pack_all();TD={'__name__':'tidy','__file__':'x'};exec(open(os.path.join(ROOT,'source','tidy.py'),encoding='utf8').read(),TD);TD['tidy_save'](ROOT+'/surfer-super.blend')
for t in arm.animation_data.nla_tracks:t.mute=False
for o in ch:o.hide_set(False)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [arm]+ch]
bpy.ops.export_scene.gltf(filepath=ROOT+'/surfer-super.glb',export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_image_format='AUTO');print('OUT saved surfers')
