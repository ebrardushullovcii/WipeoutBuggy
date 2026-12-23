# What a pit stop does to a surfer: he leaves as a racing car. Three clips on the crowd's own 20-bone skeleton, and two extras skinned to it, so all six looks can use them.
# surfers_crab.py -> surfer-crab.blend and .glb
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));exec(open(D_+'/kit.py',encoding='utf8').read())
_a=sys.argv;sys.argv=['x'];NS={'__file__':ART+'/more-weapons/source/surfers.py','__name__':'poses'};exec(open(ART+'/more-weapons/source/surfers.py',encoding='utf8').read(),NS);sys.argv=_a;pose,world_turn=NS['pose'],NS['world_turn']
bpy.ops.wm.open_mainfile(filepath=ART+'/surfers/surfer.blend',load_ui=False);arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.animation_data_clear();kip=next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
 if o not in(arm,kip):bpy.data.objects.remove(o,do_unlink=True)
for a in list(bpy.data.actions):bpy.data.actions.remove(a)
materials();ROOT_KEEP=ROOT;ROOT=os.path.join(ART,'super-weapons');new_mouth();ROOT=ROOT_KEEP;S=bpy.context.scene;S.render.fps=30;COL=S.collection
RAD=.43;WID=.36;FX,FY,RX,RY=.60,-.32,.56,.62;PB=arm.pose.bones
HUB={('hand',1):V((FX,FY,RAD)),('hand',-1):V((-FX,FY,RAD)),('foot',1):V((RX,RY,RAD)),('foot',-1):V((-RX,RY,RAD))}
def reach(a,b,l1,l2,pole):
 # two directions that take a limb of two bones from a to b, elbow towards the pole
 d=b-a;L=min(d.length,(l1+l2)*.999);d.normalize();c=(l1*l1+L*L-l2*l2)/(2*l1*L);p=(pole-d*pole.dot(d)).normalized();u=(d*c+p*sqrt(max(0,1-c*c))).normalized();return u,(d*L-u*l1).normalized()
def drive(F=I4,spin=0,hop=0,pitch=74,head=(0,0,0),sway=0,hubs=None,spine=(0,0,0)):
 """On all fours, hands and feet inside the wheels. F moves the whole car, spin turns the wheels in degrees"""
 Rf=F.to_3x3();e=Euler([radians(pitch),0,radians(sway)]).to_matrix();R0=Rf@e;eu=tuple(degrees(x) for x in R0.to_euler());H={k:F@v for k,v in (hubs or HUB).items()}
 hip=F@V((0,.36,.84+hop));args=dict(body=eu,at=tuple(hip-V((0,0,.688))),spine=spine,chest=(-6,0,0),head=head);inv=R0.transposed()
 pose(arm,**args);bpy.context.view_layer.update();L={}
 for n,m,k,pl in(('upperarm','forearm','hand',V((0,.3,.5))),('thigh','calf','foot',V((0,-.4,1)))):
  o=[]
  for s,q in((-1,'R'),(1,'L')):
   l1=(PB[m+'.'+q].bone.head_local-PB[n+'.'+q].bone.head_local).length;l2=(PB[k+'.'+q].bone.head_local-PB[m+'.'+q].bone.head_local).length;o.append(reach(PB[n+'.'+q].head.copy(),H[(k,s)],l1,l2,Rf@(pl+X*s*.8)))
  L[n]=(inv@o[0][0],inv@o[1][0]);L[m]=(inv@o[0][1],inv@o[1][1])
 pose(arm,ua=L['upperarm'],fa=L['forearm'],th=L['thigh'],ca=L['calf'],**args)
 for q,s in(('R',-1),('L',1)):
  for k,ph in(('hand',0),('foot',36)):world_turn(arm,k+'.'+q,Rf@Matrix.Rotation(radians(spin if not isinstance(spin,dict) else spin[(k,s)]),3,'X'))
def kart(f):
 # flat out. 16 frames are one turn of the wheels, 2.7 m
 a=tau*(f-1)/16;drive(at((0,.2,0),rot('Y',2.2*sin(a))@rot('X',1.2*sin(2*a))),360*(f-1)/16,.030*sin(2*a),head=(-66+5*sin(2*a+1),6*sin(a),5*sin(a)),spine=(3*sin(2*a),0,0))
def wheelie(f):
 # two wheels are plenty. The front ones paw the air
 a=tau*(f-1)/24;w=V((0,RY,RAD));F=at(w,rot('X',-40+6*sin(a))@rot('Y',4*sin(2*a)));h=dict(HUB)
 for s in(-1,1):h[('hand',s)]=HUB[('hand',s)]+V((s*.05,-.02,.10*sin(2*a+s)))
 drive(at(w,rot('Z',5*sin(a)))@F,{(k,s):360*(f-1)/24*(2 if k=='foot' else 1) for k in('hand','foot') for s in(-1,1)},.02*sin(2*a),head=(-34+6*sin(2*a),7*sin(a),0),hubs=h)
def pitstop(f):
 # up on the jack, all four wheels in the air, and somebody is doing something to him with a spanner
 a=tau*(f-1)/24;J=.62+.05*sin(4*a);h={k:v+V(((.10 if v.x>0 else -.10),(-.05 if k[0]=='hand' else .05),.16+.10*sin(4*a+i*1.7))) for i,(k,v) in enumerate(HUB.items())}
 drive(at((0,0,.5),rot('Y',5*sin(4*a)),(0,0,J)),{k:360*(f-1)/24*(1 if i%2 else -1) for i,k in enumerate(HUB)},.02*sin(8*a),head=(-60+6*sin(4*a),10*sin(2*a),24*sin(a)),hubs=h,pitch=80)
def wear(ob):
 # extras are built on the posed car and taken back to the rest pose, so they land exactly where they were built
 gn=[g.name for g in ob.vertex_groups];K={b.name:(PB[b.name].matrix@b.matrix_local.inverted()).inverted() for b in arm.data.bones};A=arm.matrix_world
 for v in ob.data.vertices:g=max(v.groups,key=lambda x:x.weight);v.co=K[gn[g.group]]@v.co
 ob.data.update();return ob
def kit(name,lite):
 b=B();n=11 if not lite else 9
 for (k,s),c in HUB.items():b.bone='%s.%s'%(k,'L' if s>0 else 'R');wheel(b,Matrix.Translation(c+X*s*.02)@(frame(Y,Z,X) if s>0 else frame(-Y,Z,-X)),RAD,WID,n,lite)
 # rear wing: his own surfboard
 b.bone='pelvis';w,c0=.92,V((0,.90,1.62));ax=rot('X',24)
 out=[(-w,.0),(-w*.90,.13),(-w*.55,.20),(0,.21),(w*.55,.20),(w*.90,.13),(w,0),(w*.90,-.13),(w*.55,-.20),(0,-.21),(-w*.55,-.20),(-w*.90,-.13)]
 b.prism(out,.055,'deck','coral',0 if lite else .018,Matrix.Translation(c0)@ax@frame(X,Y,Z),art=('deck',-w,-.225,w,.225))
 for s in(-1,1):
  b.tube([(s*.20,.52,.86),(s*.34,.78,1.16),(s*.36,.90,1.60)],.040,'navy',5 if lite else 7,sm=0 if lite else 2)
  if not lite:b.prism([(-.24,-.20),(.22,-.20),(.30,.16),(-.16,.22)],.035,'coral','navy',.01,frame(Y,Z,X,c0+V((s*(w+.012),0,0))));[b.disc(c0+V((s*(w+.012)+q*.020,.02,0)),(q,0,0),.14,'five',16) for q in(-1,1)]
 # belt that holds it, exhausts with a flame, and the flag for the smallest car on the beach
 b.tube([V((.30*sin(t),.42+.02*cos(t),.82+.24*cos(t))) for t in(tau*i/(8 if lite else 16) for i in range(8 if lite else 16))],(.035,.085),'leather',5,up=Y,closed=True)
 for s in(-1,1):
  b.tube([(s*.15,.55,.62),(s*.17,.76,.60),(s*.19,.96,.68)],[.055,.075,.095],'chrome',6 if lite else 9,sm=0 if lite else 2);b.mat='glow';b.tube([(s*.19,.95,.68),(s*.20,1.10,.73),(s*.21,1.34,.78)],[.07,.085,.004],'glowgold',6);b.tube([(s*.19,.97,.685),(s*.205,1.12,.735)],[.045,.004],'glowwhite',5) if not lite else None;b.mat='paint'
 b.tube([(.20,.60,.95),(.24,.74,1.9),(.26,.92,2.72)],[.018,.014,.010],'coral',4 if lite else 6,sm=0 if lite else 2);G=[[(V((.255+.05*sin(3.2*t+j*.4),.90+.72*t,2.68-.46*j/3-.06*t-.02*sin(4*t))),'pelvis') for j in range(4 if not lite else 2)] for t in([i/6 for i in range(7)] if not lite else [0,.5,1])]
 if lite:G=[[r[0],(r[0][0]+V((0,0,-.46)),'pelvis')] for r in G]
 cloth(b,G,'flag','coral',lambda u,v:(.02+.96*u,.98-.64*v),.02)
 # number on his back, bumper and headlights under his chin
 b.bone='spine';b.lathe([(.23,-.04),(.23,.03)],'navy',10 if lite else 18,aim((0,.14,1.085),(0,-.10,1)),cap=False);b.disc((0,.136,1.118),(0,-.10,1),.225,'five',10 if lite else 18,up=-Y,bulge=.02)
 b.bone='chest';b.tube([(-.40,-.46,.60),(-.26,-.72,.60),(0,-.78,.60),(.26,-.72,.60),(.40,-.46,.60)],.050,'chrome',5 if lite else 8,sm=0 if lite else 2,ends=not lite)
 for s in(-1,1):
  b.tube([(s*.12,-.30,.74),(s*.20,-.70,.60)],.032,'navy',5);p=V((s*.24,-.80,.68));b.lathe([(.05,-.12),(.115,-.02),(.125,.03),(.105,.04)],['navy','chrome','chrome'],8 if lite else 14,aim(p,(s*.1,-1,.05)),cap=False);b.mat='glow';b.disc(p+V((0,-.03,0)),(s*.1,-1,.05),.105,'glowwhite',8 if lite else 14,bulge=.035);b.mat='paint'
 return wear(b.make(name,rig=arm,sharp=48))
def jack(name,lite):
 b=B();b.bone='root';b.box((.46,.62,.10),'red',.0 if lite else .03,T((0,.20,.10)),1)
 for s in(-1,1):
  for y in(-.06,.46):b.lathe([(.085,-.03),(.085,.03)],'rubber',7 if lite else 10,aim((s*.25,y,.085),X))
  b.tube([(s*.10,.40,.16),(s*.09,.0,.55)],.045,'steel',5 if lite else 6);b.tube([(s*.10,.0,.16),(s*.09,.40,.55)],.045,'steel',5 if lite else 6);b.tube([(s*.09,.40,.55),(s*.08,.16,.98)],.040,'red',5)
 b.lathe([(.055,.50),(.055,1.02),(.17,1.04),(.17,1.09)],['chrome','navy','coral'],8 if lite else 12,T((0,.18,0)));b.tube([(0,.48,.16),(0,.85,.42),(0,1.55,1.02)],.030,'chrome',5 if lite else 7);b.tube([(0,1.30,.81),(0,1.58,1.05)],.045,'coral',6);return b.make(name,rig=arm,sharp=48)
drive();bpy.context.view_layer.update()
kit('Extra_KartKit',0);kit('Extra_KartKit_LOD1',1);jack('Extra_Jack',0);jack('Extra_Jack_LOD1',1)
CLIPS={'Surfer_Kart':(17,kart),'Surfer_KartWheelie':(25,wheelie),'Surfer_PitStop':(25,pitstop)}
for n,(k,fn) in CLIPS.items():
 if arm.animation_data:
  for t in arm.animation_data.nla_tracks:t.mute=True      # or an earlier clip leaks into the first frame
 S.frame_set(1);clip(arm,n,k,fn,1)
rest(arm);ch=[o for o in bpy.data.objects if o.name.startswith('Extra')]
for o in ch:print('OUT',o.name,tris(o));o.hide_render=True;o.hide_set(True)
for a in bpy.data.actions:a.use_fake_user=True
if not S.world:S.world=bpy.data.worlds.new('World')
S.world.use_nodes=True
for n,e,r in(('Key',3.6,(.8,0,-.6)),('Rim',2,(-1,0,.35))):l=bpy.data.lights.new(n,'SUN');l.energy=e;l.angle=.2;q=bpy.data.objects.new(n,l);COL.objects.link(q);q.rotation_euler=r
bg=S.world.node_tree.nodes.get('Background')
if bg:bg.inputs[0].default_value=(.6,.78,1,1);bg.inputs[1].default_value=.6
arm.animation_data.nla_tracks[0].mute=False
bpy.ops.file.pack_all();TD={'__name__':'tidy','__file__':'x'};exec(open(os.path.join(ART,'super-weapons','source','tidy.py'),encoding='utf8').read(),TD);TD['tidy_save'](ROOT+'/surfer-crab.blend')
for t in arm.animation_data.nla_tracks:t.mute=False
for o in ch:o.hide_set(False)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [arm]+ch]
bpy.ops.export_scene.gltf(filepath=ROOT+'/surfer-crab.glb',export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_image_format='AUTO');print('OUT saved surfers')
