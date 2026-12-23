# Tsunami: ten Flos do the stadium wave for the player on a growing ring of water. Plus the surfer they carry off and the flippers on the car.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
import numpy as np
RAD=30.;SEG=10;HALF=pi/SEG;WH=3.3
def ringp(t,r,z=0):return V((r*sin(t),-RAD+r*cos(t),z))   # origin: on the ground under Flo. The car is at (0,-30,0)
# ------------------------------------------------------------------ Flo's model, borrowed read-only from whale-drop
FLO={}
def same_groups(o,gn):
 # meshes keep their group names and weights when copied. Clearing the groups would wipe the weights
 for n in gn[len(o.vertex_groups):]:o.vertex_groups.new(name=n)
 assert [g.name for g in o.vertex_groups]==list(gn),'group names moved'
def fetch_flo():
 if FLO:return FLO
 with bpy.data.libraries.load(ART+'/whale-drop/whale.blend') as (x,y):y.objects=['Whale_Mesh']
 o=y.objects[0];m=next(m for m in o.data.materials if m.name.startswith('whale'));m.name='M_Flo'
 for n in m.node_tree.nodes:
  if n.type=='TEX_IMAGE' and n.image:
   i=n.image;s=2048 if 'color' in i.name else 1024
   if i.size[0]>s:i.scale(s,s);i.pack()
   i.name='Flo_'+i.name.split('_')[-1];i.filepath_raw='//'+i.name+'.png'
   for q in i.packed_files:q.filepath='//'+i.name+'.png'
 FLO.update(ob=o,mat=m);return FLO
def flo_part(keep,limit,groups,M,name):
 # keep(dominant group) picks faces; groups maps her bones to ours
 src=fetch_flo()['ob'];me=src.data.copy();me.transform(M);gn=[g.name for g in src.vertex_groups];o=bpy.data.objects.new(name,me);COL.objects.link(o)
 dom=[gn[max(v.groups,key=lambda a:a.weight).group] for v in me.vertices];bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(dom[v.index])],context='VERTS');bm.to_mesh(me);bm.free()
 for p in me.polygons:p.material_index=0
 me.materials.clear();me.materials.append(FLO['mat']);same_groups(o,gn)
 n0=tris(o)
 if n0>limit:
  # eyes, teeth and brows stay sharp
  g=o.vertex_groups.new(name='thin')
  for v in me.vertices:d=gn[max((a for a in v.groups if a.group<len(gn)),key=lambda a:a.weight).group];g.add([v.index],{'eye':.55,'lid':.6,'bro':.8}.get(d[:3],1),'REPLACE')
  m=o.modifiers.new('d','DECIMATE');m.ratio=limit/n0;m.vertex_group='thin';m.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d');o.vertex_groups.remove(o.vertex_groups['thin']);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=1e-4,edges=bm.edges[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-7],context='FACES_ONLY');bm.to_mesh(me);bm.free()
 me.validate(clean_customdata=False)   # drops faces the decimation left doubled
 W=[{} for _ in me.vertices]
 for v in me.vertices:
  for a in v.groups:k=groups(gn[a.group]);W[v.index][k]=W[v.index].get(k,0)+a.weight
 o.vertex_groups.clear();gs={k:o.vertex_groups.new(name=k) for k in sorted({k for w in W for k in w})}
 for i,w in enumerate(W):
  w=dict(sorted(w.items(),key=lambda a:-a[1])[:4]);t=sum(w.values()) or 1
  for k,x in w.items():
   if x/t>.002:gs[k].add([i],x/t,'REPLACE')
 me.uv_layers[0].name='UVMap'
 for a in [a.name for a in me.color_attributes]:me.color_attributes.remove(me.color_attributes[a])
 return o
FC=V((0,-.6,2.7));FE=V((0,-4.95,4.02));FM=Matrix.Translation((0,-.7,3.0))@rot('X',-24)@Matrix.Scale(.80,4)@Matrix.Translation(-FC)
FP={'flo':FC,'jaw':V((0,-2.5,2.9)),'lids':FE,'brows':V((0,-5.4,4.95)),'arm1_L':V((2.9,-1.7,2.2)),'arm2_L':V((5.0,-1.4,2.05)),'arm1_R':V((-2.9,-1.7,2.2)),'arm2_R':V((-5.0,-1.4,2.05)),'tail':V((0,2.9,3.05)),'fluke':V((0,6.5,4.55))}
def flo_group(n):return {'jaw':'jaw','lid_L':'lids','lid_R':'lids','brow_L':'brows','brow_R':'brows','flip1_L':'arm1_L','flip1_R':'arm1_R','flip2_L':'arm2_L','flip2_R':'arm2_R','tail1':'tail','tail2':'tail','fluke':'fluke'}.get(n,'flo')
def flo_wave():
 root=empty('FloWave');b=B();CU=[(-1.02,-1.1)]+CURL+[(1.35,-1.1)];VU=[max(.02,v) for v in [0]+VV+[0]];n=12
 per=lambda t:t/HALF*pi          # one swell per Flo, so neighbours always meet
 H=lambda t:WH*(1+.10*cos(per(t))+.035*cos(3*per(t)));W=lambda t:1+.06*sin(2*per(t))
 def sec(t,j):x,z=CU[j];h=H(t);return ringp(t,RAD+x*h*(W(t) if z>0 else 1),z*h)
 S=[-HALF*1.012+2*HALF*1.012*i/n for i in range(n+1)];b.mat='water';G=[[b.vt(sec(t,j)) for j in range(len(CU))] for t in S];U=lambda t:t/HALF*1.0
 for i in range(n):
  for j in range(len(CU)-1):b.fc([G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],'WATER',[(U(S[i]),VU[j]),(U(S[i]),VU[j+1]),(U(S[i+1]),VU[j+1]),(U(S[i+1]),VU[j])])
 f0=b.f[4*(len(CU)-1)+3];q=[b.v[k] for k in f0];nn=(q[1]-q[0]).cross(q[2]-q[0])
 if nn.dot(V((0,-1,.8)))<0:b.f=[f[::-1] for f in b.f];b.uv=[[r,u[::-1]] for r,u in b.uv]
 WHITE=lambda u,v:(u*.5,.965+.02*v)
 def foam(c,r,n=7,l=5):b.ball(c,r,'WATER',n,l,uv=WHITE)
 T_=[S[0]+(S[-1]-S[0])*i/16 for i in range(17)]
 for j,r,m in((9,.36,6),(6,.24,5),(1,.30,5),(16,.26,5)):b.tube([sec(t,j) for t in T_],[r*(1+.32*cos(4*per(t)+j)+.12*cos(6*per(t))) for t in T_],'WATER',m,uv=WHITE,cap=False)
 for i in range(6):   # foam claws hang off the lip, over the surfers
  t=S[0]+(S[-1]-S[0])*(i+.5)/6;p=sec(t,9);o=V((sin(t),cos(t),0));k=1.0+.45*((i*5)%3)/2;b.tube([p+Z*.1,p+o*.35*k-Z*.05,p+o*.42*k-Z*.55*k,p+o*.15*k-Z*1.0*k],[.22,.32,.2,0],'WATER',6,sm=2,uv=WHITE)
 r_=random.Random(3)
 CO_=[V((2.92*cos(a)*(1+.05*sin(5*a)),-1.45+1.5*sin(a)*(1+.05*cos(4*a)),2.78+.42*sin(a))) for a in [tau*i/26 for i in range(26)]]   # foam collar where she breaks through
 b.tube(CO_,[.40*(1+.34*sin(i*2.4)+.16*sin(i*1.1)) for i in range(26)],'WATER',7,uv=WHITE,closed=True)
 for i in range(20):a=tau*(i+r_.uniform(-.3,.3))/20;q=r_.uniform(1.0,1.16);foam((2.95*cos(a)*q,-1.45+1.5*sin(a)*q,2.72+.40*sin(a)+r_.uniform(-.25,.2)),r_.choice((.2,.3,.42)),6,4)
 for i in range(12):t=S[0]+(S[-1]-S[0])*(i+.5)/12;foam(sec(t,(7,8,2)[i%3])+Z*.1,r_.uniform(.18,.36),6,4)
 bn={'root':(V((0,0,0)),None),'end_L':(ringp(HALF,RAD),'root'),'end_R':(ringp(-HALF,RAD),'root')}
 for k,p in FP.items():bn[k]=(FM@p,{'arm2_L':'arm1_L','arm2_R':'arm1_R','fluke':'tail','flo':'root'}.get(k,'flo'))
 rig=armature('FloWave_Rig',bone_table(bn),root);b.bone='root';b.w=[]
 for p in b.v:   # the ends follow their own bones, in a straight line from Flo outwards, so neighbours can share a ground height
  t=max(-1,min(1,atan2(p.x,p.y+RAD)/HALF));b.w.append({'root':1-abs(t),'end_L' if t>0 else 'end_R':abs(t)})
 b.make('FloWave_Water',rig=rig,sharp=70)
 o=flo_part(lambda g:not g.startswith(('stuck','spout')),3900,flo_group,FM,'FloWave_Flo');o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.set_sharp_from_angle(angle=radians(50))
 for i,a in enumerate((-.80,-.55,.55,.80)):p=sec(HALF*a,8)+Z*.15;e=empty('RideSpot_%d'%(i+1),root,p,(0,0,-degrees(HALF*a)),.5,'SINGLE_ARROW')
 N=24;MI=FM.inverted()
 def pose(f):
  t=(f-1)/N;K=lambda *k:keys(t,k);w={}
  up=K((0,0),(.12,-.35),(.30,1.12),(.38,1),(.58,1),(.86,0),(1,0));j=.04*sin(tau*t*6)*(1 if .36<t<.6 else 0)
  B_=Matrix.Translation((0,.55*up,-.75+2.15*up))@about(FC,rot('X',4-15*up)@rot('Y',5*sin(tau*t)));w['flo']=B_
  w['jaw']=B_@about(FP['jaw'],rot('X',4+24*max(0,up)));w['lids']=B_@about(FE,rot('X',K((0,-14),(.12,46),(.28,-46),(.55,-44),(.72,10),(1,-14))));w['brows']=B_@Matrix.Translation((0,-.05,.02+.13*max(-.3,up)))
  for n,s in(('L',1),('R',-1)):
   a=K((0,-10),(.12,-24),(.30,74),(.38,62),(.58,64),(.86,-14),(1,-10))+j*60*s;c=K((0,-14),(.16,-34),(.30,-10),(.38,26),(.46,6),(.52,24),(.60,14),(.72,40),(.90,-18),(1,-14))
   w['arm1_'+n]=B_@about(FP['arm1_'+n],rot('X',-16*max(0,up))@rot('Y',-s*a)@Matrix.Scale(1.12+.24*max(0,up),4));w['arm2_'+n]=w['arm1_'+n]@about(FP['arm2_'+n],rot('Y',-s*c))
  w['tail']=B_@about(FP['tail'],rot('X',10*sin(tau*(t-.1)))@rot('Z',12*sin(tau*t*2)));w['fluke']=w['tail']@about(FP['fluke'],rot('X',26*sin(tau*(t-.25))))
  move(rig,{'root':I4,'end_L':I4,'end_R':I4,**{k:FM@m@MI for k,m in w.items()}})
 clip(rig,'Flo_StadiumWave',N+1,pose,1);rest(rig);return root
# ------------------------------------------------------------------ the surfer who gets carried off and joins in
def wave_kid(limit=5200):
 root=empty('WaveKid');old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ART+'/surfers/surfer.glb');new_mouth();new=[o for o in bpy.data.objects if o not in old];arm=next(o for o in new if o.type=='ARMATURE');kip=next(o for o in new if o.type=='MESH' and o.name.startswith('Kip'));bd=next(o for o in new if o.type=='MESH' and 'ft' in o.name)
 if arm.animation_data:arm.animation_data_clear()
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 vl=bpy.context.view_layer;vl.update()
 def wturn(tag,R3):
  p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3()@q.bone.matrix_local.to_3x3().transposed() if q else Matrix.Identity(3);p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();vl.update()
 def to(tag,nxt,d):wturn(tag,(V(HEADS[nxt])-V(HEADS[tag])).rotation_difference(V(d)).to_matrix())
 wturn('spine',Euler((radians(6),0,0)).to_matrix());wturn('chest',Euler((radians(6),0,0)).to_matrix())
 for s,k in((1,'L'),(-1,'R')):
  to('upperarm.'+k,'forearm.'+k,(s,-.05,.12));to('forearm.'+k,'hand.'+k,(s*.96,-.12,.2));wturn('hand.'+k,Euler((0,radians(-s*70),radians(s*8))).to_matrix());to('thigh.'+k,'calf.'+k,(s*.80,-.42,-.45));to('calf.'+k,'foot.'+k,(s*.22,.18,-.95));wturn('foot.'+k,Matrix.Identity(3))
 wturn('head',Euler((radians(-8),0,0)).to_matrix());dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(kip.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(kip.matrix_world);gn=[g.name for g in kip.vertex_groups]
 lo=min(v.co.z for v in me.vertices);k=bpy.data.objects.new('kid',me);COL.objects.link(k);same_groups(k,gn);me.transform(Matrix.Translation((0,0,.09-lo)))
 # the board, laid flat along X
 bm_=bd.data.copy();bm_.transform(bd.matrix_world);P_=np.array([v.co[:] for v in bm_.vertices]);c=P_.mean(0);_,_,ax=np.linalg.svd(P_-c,full_matrices=False);L,N_=ax[0],ax[2];C_=np.cross(N_,L)
 for v,q in zip(bm_.vertices,P_-c):v.co=V((q@L*1.12,q@C_*1.12,-(q@N_)*1.12))
 z1=np.percentile([v.co.z for v in bm_.vertices],80);bm_.transform(Matrix.Translation((0,0,.09-z1)));o2=bpy.data.objects.new('board',bm_);COL.objects.link(o2)
 for o in new:bpy.data.objects.remove(o,do_unlink=True)
 n0=tris(k);g=k.vertex_groups.new(name='thin');hz=[v.co.z for v in me.vertices];top=max(hz)
 for v in me.vertices:d=gn[max((a for a in v.groups if a.group<len(gn)),key=lambda a:a.weight).group];g.add([v.index],0 if d=='head' and v.co.y<-.30 and v.co.z<top-.17 else 1,'REPLACE')
 m=k.modifiers.new('d','DECIMATE');m.vertex_group='thin';m.ratio=min(1,limit/n0);vl.objects.active=k;bpy.ops.object.modifier_apply(modifier='d');k.vertex_groups.remove(k.vertex_groups['thin'])
 mp=lambda n:'arm_'+n[-1] if n.split('.')[0] in('upperarm','forearm','hand') else 'head' if n in('head','neck') else 'body' if n.split('.')[0] in('clavicle','chest','spine') else 'root';W=[{} for _ in me.vertices]
 for v in me.vertices:
  for a in v.groups:t=mp(gn[a.group]);W[v.index][t]=W[v.index].get(t,0)+a.weight
 k.vertex_groups.clear();gs={n:k.vertex_groups.new(name=n) for n in('root','body','head','arm_L','arm_R')}
 for i,w in enumerate(W):
  t=sum(w.values())
  for n,x in w.items():
   if x/t>.002:gs[n].add([i],x/t,'REPLACE')
 o2.vertex_groups.clear();g=o2.vertex_groups.new(name='root');g.add(range(len(bm_.vertices)),1,'REPLACE')
 for o in(k,o2):
  o.data.uv_layers[0].name='UVMap'
  for a in [u.name for u in o.data.uv_layers][1:]:o.data.uv_layers.remove(o.data.uv_layers[a])
  for a in [a.name for a in o.data.color_attributes]:o.data.color_attributes.remove(o.data.color_attributes[a])
  for sl in o.material_slots:sl.material.name='M_Surfer'
 dz=.09-lo;h={'root':((0,0,0),None),'body':((0,0,.80+dz),'root'),'head':((0,-.12,1.26+dz),'body'),'arm_L':((.20,-.08,1.14+dz),'body'),'arm_R':((-.20,-.08,1.14+dz),'body')};rig=armature('WaveKid_Rig',bone_table(h),root);o=join([k,o2],'WaveKid_Mesh');o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig
 N=24
 def pose(f):
  t=(f-1)/N;K=lambda *q:keys(t,q);up=K((0,0),(.12,-.25),(.30,1.1),(.38,1),(.58,1),(.86,0),(1,0));R_=rot('Y',7*sin(tau*t))@rot('X',4*sin(tau*2*t));Bd=R_@about(h['body'][0],rot('X',10-16*up));D={'root':R_,'body':Bd,'head':Bd@about(h['head'][0],rot('X',-10*up)@rot('Y',8*sin(tau*t)))}
  for n,s in(('L',1),('R',-1)):D['arm_'+n]=Bd@about(h['arm_'+n][0],rot('Y',-s*(-30+92*up+8*sin(tau*4*t)*max(0,up))))
  move(rig,D)
 clip(rig,'WaveKid_Ride',N+1,pose,1);rest(rig);return root
# ------------------------------------------------------------------ car part: the buggy joins in
def flippers():
 root=empty('TsunamiFlippers');h={'root':((0,0,0),None)};SH=V((1.44,.02,1.24));K=.34;bodies=[]
 E_=lambda s:Matrix.Translation((s*SH.x,SH.y,SH.z))@Matrix.Scale(K,4)@Matrix.Translation(-V((s*3.0,-1.62,2.2)))
 for s,n in((1,'L'),(-1,'R')):
  h['arm1_'+n]=(V((s*SH.x,SH.y,SH.z)),'root');h['arm2_'+n]=(E_(s)@FP['arm2_'+n],'arm1_'+n);h['valve_'+n]=(V((s*1.36,-.24,.86)),'root')
 rig=armature('TsunamiFlippers_Rig',bone_table(h),root);b=B()
 for s,n in((1,'L'),(-1,'R')):
  b.bone='root'
  with b.on(Matrix.Translation((s*1.12,.02,.72))@Matrix.Diagonal((s,1,1,1))):
   b.box((.07,.52,.34),'navy',.03,T((.02,0,.02)));b.box((.05,.44,.26),'teal',.03,T((.06,0,.02)))
   for y in(-.18,.18):
    for z in(-.07,.11):b.ball((.09,y,z),.024,'chrome',6,4)
   b.lathe([(.17,0),(.17,.05),(.12,.08),(.105,.16)],'brass',14,aim((.07,0,.03),X))
   b.tube([(.16,0,.03),(.24,0,.05),(.30,0,.16),(.32,0,.32),(.32,0,.44)],[.10,.105,.11,.12,.15],'gold',12,sm=2);b.lathe([(.15,0),(.215,.03),(.235,.09),(.215,.15),(.15,.17)],'brass',16,aim((.32,0,.40),(.25,0,1)))
   b.tube([(.24,-.03,.10),(.24,-.22,.14)],.055,'brass',10)
  b.bone='valve_'+n;c='red' if s>0 else 'blue';p=h['valve_'+n][0]
  with b.on(aim(p+Y*-.0,-Y)):
   for i in range(4):t=tau*i/4+.4;b.tube([(0,0,.02),(.12*cos(t),.12*sin(t),.02)],[.032,.026],c,7);b.ball((.145*cos(t),.145*sin(t),.02),.046,c,8,5)
   b.lathe([(.055,-.05),(.065,0),(.065,.05),(.045,.075)],'brass',12);b.disc((0,0,.077),Z,.045,c,12)
 bodies.append(b.make('taps',rig=rig,sharp=45))
 for s,n in((1,'L'),(-1,'R')):
  o=flo_part(lambda g,n=n:g in('flip1_'+n,'flip2_'+n),1500,lambda g,n=n:'arm2_'+n if g=='flip2_'+n else 'arm1_'+n,E_(s),'flip'+n);o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.set_sharp_from_angle(angle=radians(50));bodies.append(o)
 join(bodies,'TsunamiFlippers_Mesh');N=30
 def pose(f):
  D={'root':I4}
  for n,s in(('L',1),('R',-1)):
   a=keys(f,[(1,52),(6,34),(10,96),(12,84),(19,84),(27,50),(31,52)]);c=keys(f,[(1,24),(6,-26),(10,-30),(13,26),(15,-8),(17,22),(20,8),(24,46),(31,24)])
   D['arm1_'+n]=about(h['arm1_'+n][0],rot('Y',-s*a));D['arm2_'+n]=D['arm1_'+n]@about(h['arm2_'+n][0],rot('Y',-s*c));D['valve_'+n]=about(h['valve_'+n][0],rot('Y',s*360*smoothstep(1,14,f)))
  move(rig,D)
 clip(rig,'Flippers_Wave',N+1,pose,1);rest(rig);pose(1);return root
CURL=[(-.66,0),(-.43,.13),(-.28,.36),(-.15,.66),(.04,.92),(.26,1.02),(.48,.97),(.64,.83),(.69,.66),(.58,.73),(.44,.73),(.30,.62),(.21,.45),(.23,.28),(.36,.14),(.62,.05),(1.05,0)]
VV=[0,.13,.27,.42,.57,.70,.82,.92,1,.93,.84,.72,.58,.44,.30,.15,.0]
def build_tsunami(layout=True):
 out={}
 for n,fn,p in(('01 Flo on the wave, 1 of 10',flo_wave,(0,0,0)),('02 Carried surfer',wave_kid,(14,0,0)),('03 Flippers for the car',flippers,(18,0,0))):
  collection(n);r=fn();out[r.name]=r
  if layout:r.location=p
 return out
LODS={'WaveKid_Mesh':(.34,.15),'FloWave_Flo':(.34,.12)}
