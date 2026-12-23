# Pinball: Boing the ball, Bonk the board, the surfer stuffed into a beach ball, and the pinball machine on the roof.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
ART=os.path.dirname(ROOT);FPS=30
# ------------------------------------------------------------------ helpers
def P(az,el,r=1.):a,e=radians(az),radians(el);return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*r
def eyeball(b,c,r,d,art='eye',n=20,reach=112,up=Z):
 # a real ball with the iris painted on, so it can roll in any direction
 with b.on(aim(c,d,up)):
  v0,f0=len(b.v),len(b.f);A=[0,9,20,33,47,63,82,reach];G=[[b.vt((0,0,r))]]
  for a in A[1:]:q=radians(a);G.append([b.vt((r*sin(q)*cos(tau*i/n),r*sin(q)*sin(tau*i/n),r*cos(q))) for i in range(n)])
  uv=lambda k,i:(.5+.48*min(1,A[k]/90)*cos(tau*i/n),.5+.48*min(1,A[k]/90)*sin(tau*i/n))
  for i in range(n):
   b.fc([G[0][0],G[1][i],G[1][(i+1)%n]],art,[(.5,.5),uv(1,i),uv(1,i+1)])
   for k in range(1,len(A)-1):b.fc([G[k][i],G[k+1][i],G[k+1][(i+1)%n],G[k][(i+1)%n]],art,[uv(k,i),uv(k+1,i),uv(k+1,i+1),uv(k,i+1)])
  b.close(v0,f0)
def move(arm,D):
 # D: bone -> matrix in model space that carries the rest shape to its pose. Every bone is keyed exactly, nothing shears
 for p in arm.pose.bones:
  B0=p.bone.matrix_local;q=p.parent;M=D.get(p.name,D.get(q.name,I4) if q else I4)
  p.matrix_basis=B0.inverted()@(D.get(q.name,I4) if q else I4).inverted()@M@B0
def about(c,M):return Matrix.Translation(V(c))@M@Matrix.Translation(-V(c))
def rot(ax,deg):return Matrix.Rotation(radians(deg),4,ax)
def scl(x,y,z):return Matrix.Diagonal((x,y,z,1))
def keys(f,K):
 # K: (frame, value) with soft steps between
 if f<=K[0][0]:return K[0][1]
 for (a,x),(c,y) in zip(K,K[1:]):
  if f<=c:return x+(y-x)*smoothstep(a,c,f)
 return K[-1][1]
def bone_table(d):return {k:(h,V(h)+Z*.3,p) for k,(h,p) in d.items()}   # all bones point up, so squashing never shears
def bulb(b,p,r,c='glowgold',n=8,l=5):b.mat='glow';b.ball(p,r,c,n,l);b.mat='paint'
def join(obs,name):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=o.data.name=name;return o
STRIPE=((.10,'cream'),(.30,'coral'),(.38,'cream'),(.47,'teal'),(.52,'navy'),(9,'orange'))
def stripe(e):   # e: 0 at the tip, 1 at the bend
 return next(c for a,c in STRIPE if e<=a)
# ------------------------------------------------------------------ Boing, the giant ball. 4 m across
R0=2.0;EYES=((23,24,.76),(-20,22,.62));BROW=V((0,-1.62,1.62))
def mouth_line(n=22):
 # laughing D: (az, el) all the way round
 o=[]
 for i in range(n):t=i/n;a=-42+84*t;o.append((a,-2-9*(1-(a/42)**2)))
 for i in range(n):t=i/n;a=pi*t;o.append((42*cos(a)*(1-.10*sin(a)),-2-52*sin(a)**.85))
 return o
def boing():
 root=empty('Boing');rig=armature('Boing_Rig',bone_table({'root':((0,0,0),None),'body':((0,0,0),'root'),'eye_L':(P(*EYES[0][:2],1.75),'root'),'eye_R':(P(*EYES[1][:2],1.75),'root'),'brow':(BROW,'root'),'tongue_1':((0,-1.30,-.95),'root'),'tongue_2':((0,-2.02,-1.13),'tongue_1')}),root)
 # vinyl skin with a real mouth cut out of it
 b=B();b.bone='body';b.ball((0,0,0),R0,'ball',40,24,uv=lambda u,v:(u,v),phase=20);skin=b.make('skin',rig=rig,sharp=60)
 L=mouth_line();c=B();n=len(L);cx,cy=0,-24
 rows=[];v0,f0=0,0;G=[]
 for r,k in((2.4,1.0),(1.95,1.0),(1.35,.92),(1.02,.66)):G.append([c.vt(P(cx+(a-cx)*k,cy+(e-cy)*k,r)) for a,e in L])
 for i in range(3):
  for j in range(n):c.fc([G[i][j],G[i][(j+1)%n],G[i+1][(j+1)%n],G[i+1][j]],'mouth' if i<2 else 'mouthdk')
 c.fc(G[0][::-1],'mouth');c.fc(G[3],'mouthdk');c.close(0,0);cut=c.make('cut')
 bm=bmesh.new();bm.from_mesh(cut.data);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cut.data);bm.free()
 m=skin.modifiers.new('cut','BOOLEAN');m.object=cut;m.solver='EXACT';skin.modifiers.move(1,0);bpy.context.view_layer.objects.active=skin;bpy.ops.object.modifier_apply(modifier='cut');bpy.data.objects.remove(cut,do_unlink=True)
 g=skin.vertex_groups['body'];g.add(range(len(skin.data.vertices)),1,'REPLACE')
 b=B();b.bone='body'
 b.tube([P(a,e,2.0) for a,e in L],.085,'navy',6,closed=True)
 # raised seams between the panels
 for u in(0,170,330,694,854):
  az=(u/1024-.5)*360;b.tube([P(az,e,2.0) for e in range(-76,77,11)],.036,'navy',5)
 # upper teeth with a gap, two stragglers below
 top=[(a,-2-9*(1-(a/42)**2)) for a in range(-42,43)]
 def at(a):return -2-9*(1-(a/42)**2)
 for a,w,h in((-30,8.6,.30),(-20,9.4,.40),(-9.5,10.4,.46),(12.5,11.0,.48),(23.5,9.4,.40),(32,7.2,.28)):
  p=P(a,at(a)+.5,1.93);d=P(a,at(a)+.5);ww=2*sin(radians(w/2))*1.95
  b.box((ww*.96,.22,h+.12),'tooth',.08,Matrix.Translation(p-Z*(h*.5-.02))@Matrix((d.cross(Z).normalized()*-1,-d,Z)).transposed().to_4x4(),1)
 for a,w,h in((-16,9,.26),(-6,8.4,.22)):
  e=-2-52*sqrt(max(0,1-(a/42)**2))**.85;p=P(a,e+2.5,1.90);b.box((.30,.20,h+.14),'tooth',.07,Matrix.Translation(p+Z*h*.4)@rot('Z',a),1)
 # cheeks
 for s in(-1,1):b.ball(P(s*51,-4,1.93),(.30,.30,.24),'pink',14,8)
 # eye sockets
 for (az,el,r) in EYES:
  d=P(az,el);b.ring((0,0,0),sqrt(max(.01,4-((4-r*r+1.75**2)/3.5)**2))*1.0,.10,'navy',28,8,M=aim(d*((4-r*r+1.75**2)/3.5),d))
 # rubber pinball ring from ear to ear, with bulbs
 b.tube([V((2.0*cos(t),.34,2.0*sin(t))) for t in [tau*i/40 for i in range(40)]],[(.17,.11)]*40,'navy',6,closed=True,up=Y)
 b.tube([V((2.075*cos(t),.34,2.075*sin(t))) for t in [tau*i/40 for i in range(40)]],[(.10,.075)]*40,'coral',5,closed=True,up=Y)
 for i in range(18):t=tau*(i+.5)/18;p=V((2.12*cos(t),.34,2.12*sin(t)));b.lathe([(.16,-.02),(.15,.05)],'brass',8,aim(p,p-Y*p.y),cap=False);bulb(b,p+(p-Y*p.y).normalized()*.05,.135,'glowgold' if i%2 else 'glowwhite')
 # valve and a repair patch
 d=P(150,38);b.lathe([(.24,-.05),(.25,.04),(.13,.07),(.11,.20),(.15,.22),(.15,.30),(.08,.32)],['vcream','vcream','vcream','vcream','coral','coral'],16,aim(d*2,d))
 d=P(-100,-24)
 for q in(-1,1):b.box((.74,.20,.05),'cream',.02,aim(d*2.0,d)@rot('Z',45*q))
 parts=[b.make('trim',rig=rig,sharp=50)]
 b=B()
 for (az,el,r),nm in zip(EYES,('eye_L','eye_R')):b.bone=nm;eyeball(b,P(az,el,1.75),r,P(az*.45,el*.35),n=22)
 # the eyebrow is a boomerang
 b.bone='brow';pts=catmull([V(p) for p in((-1.62,-1.20,2.36),(-1.24,-1.42,1.98),(-.80,-1.72,1.66),(-.36,-2.02,1.42),(0,-2.10,1.36),(.36,-2.02,1.42),(.80,-1.72,1.66),(1.24,-1.42,1.98),(1.62,-1.20,2.36))],4);N_=len(pts);rows=[];sw=[]
 for i,p in enumerate(pts):
  t=i/(N_-1);e=min(t,1-t)*2;tn=(pts[min(N_-1,i+1)]-pts[max(0,i-1)]).normalized();nn=V((p.x*.25,-1,.55)).normalized();o=tn.cross(nn).normalized();nn=o.cross(tn);w=.33*min(1,e/.28)**.55*(1+.10*e);rows.append((p,o*w,nn*.12*min(1,(e+.02)/.2)**.5));sw.append(stripe(min(t,1-t)*2))
 b.loft(rows,sw,12,k=.8)
 for sg in(-1,1):b.tube([rows[i][0]+rows[i][1]*sg*.98 for i in range(1,N_-1)],.05,'navy',6)
 # tongue, long enough to flap in the wind
 T_=[(-1.02,-.98,.30,0),(-1.35,-.96,.40,0),(-1.70,-1.00,.43,.25),(-2.02,-1.13,.44,.6),(-2.22,-1.36,.43,1),(-2.30,-1.64,.38,1),(-2.31,-1.86,.25,1),(-2.31,-1.95,0,1)]
 rows=[];ws=[]
 for i,(y,z,w,k) in enumerate(T_):
  a,c=T_[max(0,i-1)],T_[min(7,i+1)];t=V((0,c[0]-a[0],c[1]-a[1])).normalized();nn=X.cross(t);rows.append(((0,y,z),X*w,nn*(-.13 if w else 0)));ws.append({'tongue_1':1-k,'tongue_2':k})
 b.loft(rows,'tongue',14,ws=ws,ring=lambda i,a,d:(a,d-(.55*max(0,1-abs(a)*3.2) if d<0 or d>0 and abs(a)<.3 else 0)*(1 if d>0 else 0)),k=.9)
 parts.append(b.make('face',rig=rig,sharp=60));m=join([skin]+parts,'Boing_Mesh');m.data.polygons.foreach_set('use_smooth',[True]*len(m.data.polygons));m.data.set_sharp_from_angle(angle=radians(48))
 # ---- clips. In place: the game moves the root along the jump, touching down at frame 1
 N=20
 def pose(f,flip=False):
  t=(f-1)/N;z=keys(f,[(1,.60),(4,1.20),(8,1.02),(14,1.0),(18,1.12),(21,.60)]);x=1/sqrt(z)
  turnz=keys(f,[(1,0),(6,-9),(11,5),(16,9),(21,0)]) if not flip else 0
  Rb=rot('Y',turnz)@rot('X',keys(f,[(1,0),(4,-8),(10,10),(17,8),(21,0)]))
  if flip:Rb=rot('X',360*smoothstep(3.5,17.5,f))
  S=about((0,0,-R0),scl(x,x,z));D={'root':I4,'body':S@Rb};pop=1+.26*max(0,1-z)/.4
  for i,nm in enumerate(('eye_L','eye_R')):
   az,el,r=EYES[i];c0=P(az,el,1.75);c1=(S@Rb)@c0;sp=(360*t+(0,150)[i])*(1,-2)[i];w=keys(f,[(1,.15),(4,1),(17,1),(21,.15)]);lk=rot('Z',26*w*sin(radians(sp)))@rot('X',24*w*cos(radians(sp))+(1-w)*18)@rot('Z',(1-w)*(-24,24)[i]);D[nm]=Matrix.Translation(c1)@Rb@lk@scl(pop,pop,pop)@Matrix.Translation(-c0)
  # eyebrow: slammed down on the bounce, then off it goes, two turns, and back
  a=smoothstep(3,17.5,f);up=keys(f,[(1,-.24),(3,.05),(10.5,2.0),(17.5,.10),(18.5,-.10),(19.5,.03),(21,-.24)]);fly=min(1,max(0,up)/.6);lean=rot('X',keys(f,[(1,0),(6,52),(14,52),(17.5,0)]));c1=(S@(rot('Y',turnz) if not flip else I4))@BROW
  D['brow']=Matrix.Translation(c1+V((0,.25*fly,up)))@lean@rot(V((0,-1,.55)).normalized(),-720*a)@Matrix.Translation(-BROW)
  # tongue trails behind the movement
  l=keys(f,[(1,8),(3,-14),(6,-30),(11,20),(15,86),(18,96),(21,8)]);c0=V((0,-1.30,-.95));c1=(S@Rb)@c0;D['tongue_1']=Matrix.Translation(c1)@Rb@rot('X',-l*.18)@Matrix.Translation(-c0);h2=V((0,-2.02,-1.13));D['tongue_2']=D['tongue_1']@about(h2,rot('Z',10*sin(tau*t*2))@rot('X',-l*.9))
  move(rig,D)
 clip(rig,'Boing_Bounce',N+1,pose,1);clip(rig,'Boing_Flip',N+1,lambda f:pose(f,True),1);rest(rig);return root
# ------------------------------------------------------------------ Bonk, the giant boomerang. 4.5 m tip to tip
def bonk():
 K=2.2;root=empty('Bonk');rig=armature('Bonk_Rig',bone_table({'root':((0,0,0),None),'mid':((0,0,0),'root'),'wing_L':((.62,.18,0),'root'),'wing_R':((-.62,.18,0),'root'),'nose':((0,-.20,0),'root')}),root)
 pts=[p*K for p in catmull([V(p) for p in((-1.02,.62,0),(-.80,.36,0),(-.44,.02,0),(-.17,-.17,0),(0,-.215,0),(.17,-.17,0),(.44,.02,0),(.80,.36,0),(1.02,.62,0))],5)];n=len(pts);L=[0]
 for a,c in zip(pts,pts[1:]):L.append(L[-1]+(c-a).length)
 rows=[];ws=[];TH=.17
 def wt(p):k=smoothstep(.55,1.35,abs(p.x));return {'mid':1-k,'wing_L' if p.x>0 else 'wing_R':k} if k>0 else {'mid':1}
 for i,p in enumerate(pts):
  t=L[i]/L[-1];e=min(t,1-t)*2;d=(pts[min(n-1,i+1)]-pts[max(0,i-1)]).normalized();o=V((-d.y,d.x,0));w=.275*K*min(1,e/.30)**.55*(1+.16*e**3) if e>0 else 0;rows.append((p,o*w,Z*(TH*min(1,e/.2)**.5 if e>0 else 0)));ws.append(wt(p))
 b=B();b.loft(rows,'board',16,k=.8,ws=ws,uv=lambda u,v:(L[min(n-1,round(v*(n-1)))]/L[-1],.5+.5*sin(tau*u)))
 for sg in(-1,1):b.tube([rows[i][0]+rows[i][1]*sg*.98 for i in range(1,n-1)],.07,'navy',7,ws=ws[1:-1])
 def on(px,py):
  # art pixels (1024 x 320) to a point on the deck
  s=px/1024*L[-1];i=max(0,min(n-2,next((k for k in range(n-1) if L[k+1]>=s),n-2)));q=(s-L[i])/(L[i+1]-L[i]);c,o,h=[rows[i][k].lerp(rows[i+1][k],q) for k in(0,1,2)];a=max(-1,min(1,1-2*py/320));return c+o*copysign(abs(a)**.8,a)+h*max(0,1-a*a)**.4
 bz=lambda t,a,m,c:tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,m,c))
 for side in(0,180):   # the same face on both decks
  with b.at((0,0,0),(0,side,0)):
   def tooth(p,q,tip,h=.11):
    a,c,e=on(*p),on(*q),on(*tip);w_=wt((a+c)*.5);w_=w_ if not side else {({'wing_L':'wing_R','wing_R':'wing_L'}.get(k,k)):v for k,v in w_.items()};v0,f0=len(b.v),len(b.f);m=(a+c+e)/3;G=[b.vt(x+(m-x)*k+Z*z,w_) for z,k in((-.04,0),(h*.7,.04),(h,.22)) for x in(a,c,e)]
    for r_ in(0,3):
     for j in range(3):b.fc([G[r_+j],G[r_+(j+1)%3],G[r_+3+(j+1)%3],G[r_+3+j]],'tooth')
    b.fc(G[6:9],'tooth');b.fc(G[0:3][::-1],'tooth');b.close(v0,f0)
   for i in range(9):
    t0,t1=.035+i*.103,.035+(i+1)*.103;p,q=bz(t0,(262,148),(512,222),(762,148)),bz(t1,(262,148),(512,222),(762,148));tooth(p,q,((p[0]+q[0])/2,(p[1]+q[1])/2+62-abs(i-4)*7))
   low=[(1-t)**3*V((270,156))+3*t*(1-t)**2*V((334,318))+3*t*t*(1-t)*V((690,318))+t**3*V((754,156)) for t in [i/60 for i in range(61)]]
   for i in range(8):p,q=low[7+i*6],low[12+i*6];m=(p+q)/2;tooth(tuple(p),tuple(q),(m.x,m.y-54))
   b.bone='mid'
   U_=[bz(i/24,(250,138),(512,214),(774,138)) for i in range(25)];b.tube([on(*p)+Z*.01 for p in U_],[.02]+[.052]*23+[.02],'navy',6,ws=[wt(on(*p)) if not side else {({'wing_L':'wing_R','wing_R':'wing_L'}.get(k,k)):v for k,v in wt(on(*p)).items()} for p in U_])
   # both eyes stare at the nose
   for s in(-1,1):
    c=on(512+s*104,84);r=.40 if s>0 else .33;eyeball(b,c+Z*.04,r,V((-s*.42,-.34,1)),n=18,reach=100,up=Y);b.ring((0,0,0),r*1.0,.06,'navy',22,6,M=Matrix.Translation(c+Z*.05))
    q=c+Z*(r*.86);b.tube([q+V((s*.44,.34,-.10)),q+V((s*.18,.24,.08)),q+V((-s*.16,.05,.10))],[(.07,.05),(.12,.07),(.09,.06)],'ink',8,sm=3,ends=True)
   b.bone=None
 # the nose is a beach ball stuck right through the bend
 b.bone='nose';nz=.48;b.ball((0,-.16,0),nz,lambda i,j:'vcream' if i in(4,5) or i in(0,9) else 'vcoral',18,10,rot=(0,0,0));[b.ring((0,-.16,z),sqrt(nz*nz-z*z),.018,'navy',18,4) for z in(-nz*sin(pi/10),nz*sin(pi/10))]
 # rubber bands and lamps on the tips
 for sg in(-1,1):
  for q in(.115,.155):
   i=round((q if sg<0 else 1-q)*(n-1));c,o,h=rows[i];b.bone='wing_L' if sg>0 else 'wing_R';b.tube([c+o*1.04*copysign(abs(cos(a))**.8,cos(a))+h*1.10*copysign(abs(sin(a))**.8,sin(a)) for a in [tau*k/18 for k in range(18)]],.055,'red',6,closed=True)
  i=round((.045 if sg<0 else .955)*(n-1));c,o,h=rows[i]
  for z in(-1,1):b.lathe([(.15,0),(.14,.05)],'brass',12,aim(c+h*z*.95,Z*z));bulb(b,c+h*z+Z*z*.05,.115,'glowwhite')
  for q,hh in((.23,.42),(.31,.34)):
   i=round((q if sg<0 else 1-q)*(n-1));p,o,h=rows[i];d=(pts[i+1]-pts[i-1]).normalized()*sg;b.prism([(-.20,0),(.20,0),(.36,hh),(.20,hh*.92)],.07,'coral','coral',.02,frame(d,-Z,d.cross(-Z),p-Z*TH*.85+o*(-.55)))
 b.bone=None;b.make('Bonk_Mesh',rig=rig,sharp=48)
 N=20
 def pose(f):
  t=(f-1)/N;w=keys(f,[(1,-24),(4,26),(8,-9),(12,6),(17,10),(21,-24)]);dip=keys(f,[(1,-.30),(4,.12),(9,0),(17,0),(21,-.30)]);Q=rot('Z',-360*t);M=Q@Matrix.Translation((0,0,dip))
  hon=keys(f,[(1,.62),(3,1.45),(6,.9),(9,1.06),(13,1),(18,1),(21,.62)]);move(rig,{'root':Q,'mid':M,'wing_L':M@about((.62,.18,0),rot('Y',-w)),'wing_R':M@about((-.62,.18,0),rot('Y',w)),'nose':M@about((0,-.20,0),scl(hon,hon,hon))})
 clip(rig,'Bonk_Bounce',N+1,pose,1);rest(rig);return root
# ------------------------------------------------------------------ the surfer stuffed into a beach ball
HEADS={'upperarm.R':(-.2,-.05,1.16),'forearm.R':(-.37,-.12,.89),'hand.R':(-.47,-.35,1.13),'upperarm.L':(.2,-.05,1.16),'forearm.L':(.32,.04,.86),'hand.L':(.36,-.25,.93),'thigh.R':(-.1,0,.73),'calf.R':(-.16,-.07,.41),'foot.R':(-.2,.02,.12),'thigh.L':(.1,0,.73),'calf.L':(.16,-.07,.41),'foot.L':(.2,.02,.12)}
KC=V((0,-.04,.80));KR=.66
def surfer_mesh(limit=1700):
 # approved surfer, arms and legs flung out, everything hidden by the ball removed. Keeps the surfers' own shared material
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ART+'/surfers/surfer.glb');new_mouth();new=[o for o in bpy.data.objects if o not in old];arm=next(o for o in new if o.type=='ARMATURE');kip=next(o for o in new if o.type=='MESH' and o.name.startswith('Kip'))
 if arm.animation_data:arm.animation_data_clear()
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 vl=bpy.context.view_layer;vl.update()
 def wturn(tag,R3):
  p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3()@q.bone.matrix_local.to_3x3().transposed() if q else Matrix.Identity(3);p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();vl.update()
 def to(tag,nxt,d):wturn(tag,(V(HEADS[nxt])-V(HEADS[tag])).rotation_difference(V(d)).to_matrix())
 for s,k in((1,'L'),(-1,'R')):
  to('upperarm.'+k,'forearm.'+k,(s,-.05,.02+.10*s));to('forearm.'+k,'hand.'+k,(s*.95,-.12,.30+.18*s));wturn('hand.'+k,Euler((0,radians(-s*62),radians(s*8))).to_matrix());to('thigh.'+k,'calf.'+k,(s*.62,-.18,-.75));to('calf.'+k,'foot.'+k,(s*.66,-.12,-.70));wturn('foot.'+k,Euler((radians(-24),radians(-s*22),radians(s*30))).to_matrix())
 wturn('head',Euler((radians(-10),radians(7),0)).to_matrix())
 dg=bpy.context.evaluated_depsgraph_get();ev=kip.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg);me.transform(kip.matrix_world);gn=[g.name for g in kip.vertex_groups]
 part=[]
 for v in kip.data.vertices:g=max(v.groups,key=lambda a:a.weight);part.append(gn[g.group])
 def limb(t):
  s='_'+t[-1] if t[-2:] in('.L','.R') else '';return 'arm'+s if t.split('.')[0] in('upperarm','forearm','hand','clavicle') else 'leg'+s if t.split('.')[0] in('thigh','calf','foot') else 'head' if t in('head','neck') else 'ball'
 part=[limb(t) for t in part];bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();[bm.verts.layers.deform.remove(x) for x in list(bm.verts.layers.deform.values())];lay=bm.verts.layers.int.new('part');names=['ball','head','arm_L','arm_R','leg_L','leg_R']
 for v,t in zip(bm.verts,part):v[lay]=names.index(t);v.co+=(V((0,0,.10)) if t=='head' else V((0,0,0)))
 gone=[v for v in bm.verts if (v.co-KC).length<KR*.95 or names[v[lay]]=='ball'];bmesh.ops.delete(bm,geom=gone,context='VERTS');bm.to_mesh(me);bm.free();ob=bpy.data.objects.new('kid',me);COL.objects.link(ob);ob.vertex_groups.clear()   # the mesh remembers the surfer's own group names
 for o in new:bpy.data.objects.remove(o,do_unlink=True)
 # the approved face keeps every triangle, only hair and limbs get lighter
 g=ob.vertex_groups.new(name='thin');head=names.index('head');face=lambda c:c.y<-.20 and abs(c.x)<.40 and 1.40<c.z<1.90
 for v,q in zip(ob.data.vertices,ob.data.attributes['part'].data):g.add([v.index],0 if q.value==head and face(v.co) else 1,'REPLACE')
 n0=tris(ob);keep=sum(len(f.vertices)-2 for f in ob.data.polygons if all(ob.data.attributes['part'].data[i].value==head and face(ob.data.vertices[i].co) for i in f.vertices));print('OUT kid start',n0,'face',keep,flush=True)
 m=ob.modifiers.new('d','DECIMATE');m.vertex_group='thin';m.ratio=min(1,(keep+limit)/n0);bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['thin'])
 at=ob.data.attributes['part'];gs=[ob.vertex_groups.new(name=n) for n in names]
 for i,a in enumerate(at.data):gs[max(0,min(5,a.value))].add([i],1,'REPLACE')
 ob.data.attributes.remove(ob.data.attributes['part'])
 ob.data.uv_layers[0].name='UVMap'
 for sl in ob.material_slots:sl.material.name='M_Surfer'
 return ob
def kid():
 root=empty('BallKid');h={'root':((0,0,0),None),'ball':(KC,'root'),'head':((0,-.09,1.40),'root'),**{k+'_'+t:(KC+V((s_*x,y,z)).normalized()*KR*.93,'root') for t,s_ in(('L',1),('R',-1)) for k,x,y,z in(('arm',.55,-.06,.36),('leg',.52,-.15,-.62))}};rig=armature('BallKid_Rig',bone_table(h),root);k=surfer_mesh()
 b=B();b.bone='ball';col=('coral','cream','teal','yellow','cream','blue')
 b.ball(KC,KR,lambda i,j:'vcream' if i in(0,7) else 'v'+col[(j//3)%6],18,8,phase=1.5)
 for q in range(6):t=tau*(q*3+1.5)/18;b.tube([KC+V((sin(t)*cos(e),-cos(t)*cos(e),sin(e)))*KR*1.002 for e in [radians(a) for a in range(-66,67,22)]],.014,'navy',4)
 d=V((0,-1,-.02));b.disc(KC+d*KR*.985,d,.25,'star',18,bulge=.045)
 b.ring(KC+Z*KR*.93,.27,.055,'coral',18,6)
 for p in k.data.vertices:pass
 for s in(-1,1):
  b.bone='arm_L' if s>0 else 'arm_R';a=V((s*.55,-.06,.36));b.ring((0,0,0),.125,.04,'coral',12,5,M=aim(KC+a.normalized()*KR*.97,a));b.bone='leg_L' if s>0 else 'leg_R';a=V((s*.52,-.15,-.62));b.ring((0,0,0),.14,.04,'coral',12,5,M=aim(KC+a.normalized()*KR*.97,a))
 b.bone='ball';b.lathe([(.05,0),(.045,.07),(.06,.08),(.05,.11)],'coral',8,aim(KC+V((.35,.75,.5)).normalized()*KR*.98,(.35,.75,.5)))
 m=b.make('suit',rig=rig,sharp=55);k.parent=rig;j=join([m,k],'BallKid_Mesh')
 N=16
 def pose(f):
  t=(f-1)/N;z=keys(f,[(1,.70),(4,1.14),(8,1),(14,1.05),(17,.70)]);x=1/sqrt(z);S=about((0,0,.14),scl(x,x,z));tilt=rot('Y',7*sin(tau*t));D={'root':I4,'ball':S@about(KC,tilt)}
  def carry(n,lift,Rq):c0=V(h[n][0]);c1=(S@about(KC,tilt))@c0;D[n]=Matrix.Translation(c1+Z*lift)@Rq@Matrix.Translation(-c0)
  carry('head',keys(f,[(1,-.07),(4,.02),(9,.05),(17,-.07)]),rot('Y',-9*sin(tau*t))@rot('X',keys(f,[(1,14),(5,-12),(12,6),(17,14)])))
  fl=keys(f,[(1,-34),(5,38),(9,-18),(13,30),(17,-34)])
  carry('arm_L',0,rot('Y',-fl));carry('arm_R',0,rot('Y',fl));lg=keys(f,[(1,-20),(5,14),(9,-14),(13,12),(17,-20)]);carry('leg_L',0,rot('X',lg)@rot('Y',10));carry('leg_R',0,rot('X',-lg)@rot('Y',-10));move(rig,D)
 clip(rig,'BallKid_Bounce',N+1,pose,1);rest(rig);return root
# ------------------------------------------------------------------ car part: a pinball machine across the roof
MACHINE_SPOT=(0,.30,2.18)
def machine():
 root=empty('PinballMachine');RX=[-.30,-.15,0,.15,.30];RC=(.50,.655)
 h={'root':((0,0,0),None),'plunger':((0,.10,.36),'root'),'spring':((0,.34,.36),'root'),'flip_L':((.46,.50,.42),'root'),'flip_R':((-.46,.50,.42),'root')}
 # reel_1 is the leftmost digit as the player sees it from behind
 for i in range(5):h['reel_%d'%(i+1)]=((RX[::-1][i],RC[0],RC[1]),'root')
 rig=armature('PinballMachine_Rig',bone_table(h),root);b=B();b.bone='root'
 for x in(-1,1):
  for y in(-.34,.42):b.box((.10,.16,.20),'navy',.02,T((x*.27,y,-.02)));b.ball((x*.27,y-.085,.0),.022,'chrome',6,4)
 b.box((.74,1.14,.13),'teal',.035,T((0,0,.10)));b.box((.78,.08,.17),'coral',.03,T((0,-.56,.115)))
 b.prism([(-.32,-.50),(.32,-.50),(.32,.50),(-.32,.50)],.02,'navy','navy',0,T((0,0,.172),(0,0,180)),art=('table',-.32,-.48,.32,.48),back=False)
 for x in(-1,1):b.tube([(x*.345,-.54,.18),(x*.345,-.54,.25),(x*.345,-.40,.265),(x*.345,.36,.265)],.028,'gold',8,sm=2,ends=True);[bulb(b,(x*.375,-.42+.155*i,.13),.030,'glowgold' if i%2 else 'glowwhite') for i in range(6)]
 for x,y,c in((.145,-.26,'red'),(-.145,-.26,'yellow'),(0,-.10,'teal')):
  b.lathe([(.055,.17),(.05,.23),(.095,.235),(.10,.26),(.085,.285)],['chrome','cream',c,c],16,T((x,y,0)));b.mat='glow';b.prism(star(.07,.45,5,pi),.016,'glowgold','navy',.003,T((x,y,.292)));b.mat='paint'
 # horn at the front, straight from the beach ball's air pump, open at both ends
 b.lathe([(.17,-.05),(.18,.02),(.24,.12),(.34,.24),(.365,.26),(.355,.30),(.315,.27),(.21,.12),(.15,.02),(.15,-.05)],['chrome','coral','coral','cream','cream','coral','ink','ink','ink'],22,aim((0,-.50,.41),(0,-1,.42)),cap=False)
 for x in(-1,1):b.tube([(x*.20,-.44,.16),(x*.22,-.52,.34)],.03,'navy',8)
 # post that holds the plunger
 b.box((.16,.07,.26),'navy',.02,T((0,.36,.28)));b.lathe([(.075,-.05),(.075,.05)],'chrome',12,aim((0,.36,.36),Y))
 # score box, open towards the player
 for x in(-1,1):b.box((.07,.10,.36),'navy',.02,T((x*.40,.50,.30)));b.box((.09,.27,.36),'orange',.03,T((x*.435,.50,RC[1])))
 b.box((.96,.27,.09),'orange',.03,T((0,.50,RC[1]+.185)));b.box((.96,.27,.08),'orange',.03,T((0,.50,RC[1]-.18)));b.box((.84,.05,.34),'navy',.01,T((0,.375,RC[1])))
 for x in(-.225,-.075,.075,.225):b.box((.014,.07,.28),'navy',.004,T((x,.605,RC[1])))
 b.prism([(-.30,0),(.30,0),(.34,.05),(.30,.17),(-.30,.17),(-.34,.05)],.07,'coral','navy',.012,BACK((0,.52,RC[1]+.22)),art=('sign',-.34,0,.34,.17))
 for i in range(9):x=-.42+.105*i;bulb(b,(x,.638,RC[1]+.187),.024,'glowwhite' if i%2 else 'glowgold');bulb(b,(x,.638,RC[1]-.18),.024,'glowgold' if i%2 else 'glowwhite')
 for x in(-1,1):b.disc((x*.482,.50,RC[1]),(x,0,0),.12,'five',18,bulge=.012)
 # score reels: 36 degrees per digit
 for i in range(5):
  nm='reel_%d'%(i+1);c=V(h[nm][0]);b.bone=nm;n=20;v0,f0=len(b.v),len(b.f);r=.142;G=[[b.vt(c+V((s*.066,r*cos(tau*(j-1)/n),r*sin(tau*(j-1)/n)))) for j in range(n)] for s in(-1,1)]
  for j in range(n):
   # digit 0 faces the player (+Y); drum turning about +X by +36 degrees brings up the next digit
   a,q=.05-(j-1)/n,.05-j/n;k=floor((a+q)/2);a-=k;q-=k;b.fc([G[0][j],G[0][(j+1)%n],G[1][(j+1)%n],G[1][j]],'digits',[(a,1),(q,1),(q,0),(a,0)])
  b.fc(G[0][::-1],'navy');b.fc(G[1],'navy');b.close(v0,f0)
 # plunger: glove in front, big red knob out of the back
 b.bone='plunger';b.tube([(0,-.10,.36),(0,.80,.36)],.026,'chrome',8);b.ball((0,.86,.36),.095,'red',14,9);b.lathe([(.05,0),(.07,.03)],'gold',12,aim((0,.75,.36),Y))
 with b.on(Matrix.Translation((0,-.06,.36))@rot('X',90)):
  b.lathe([(.09,-.02),(.125,.0),(.135,.04),(.125,.08),(.10,.10)],['coral','coral','cream','coral'],14)
  b.ball((0,0,.21),(.15,.135,.135),'white',14,9,k=.85)
  for x in(-.105,-.035,.035,.105):b.tube([(x,.10,.24),(x*1.02,.06,.335),(x,-.03,.335),(x*.95,-.085,.27)],[.048,.052,.05,.044],'white',8,sm=2,ends=True)
  b.tube([(.13,-.02,.17),(.15,-.09,.25),(.06,-.125,.29)],[.046,.05,.043],'white',8,sm=2,ends=True)
 b.bone='spring';b.tube([(.085*cos(t*.9),.32-.38*t/42,.36+.085*sin(t*.9)) for t in range(43)],.019,'chrome',5)
 # flippers cut from the boomerang
 for s,nm in((1,'flip_L'),(-1,'flip_R')):
  b.bone=nm;rows=[];sw=[]
  for i in range(11):t=i/10;w=.115*(1-.45*t)*(1 if i<10 else .45);rows.append(((s*(.46+.37*t),.50,.42+.02*t),Z*w,Y*.045*(1 if i<10 else .5)));sw.append(stripe(1-t*.98))
  b.loft(rows,sw,12,k=.75);b.lathe([(.07,-.07),(.07,.07),(.04,.085)],'gold',14,aim((s*.46,.50,.42),Y));b.tube([V(p)+q for p,q,_ in rows[1:-1]],.018,'navy',5);b.tube([V(p)-q for p,q,_ in rows[1:-1]],.018,'navy',5)
 b.make('PinballMachine_Mesh',rig=rig,sharp=45);empty('Ball_Spawn',root,(0,-.86,.56),(0,0,0),.12,'SPHERE')
 # wind up, then five punches, one ball each
 HIT=(10,13,16,19,22);N=33
 def pull(f):
  k=[(1,0),(7,.17),(8.5,.17)]
  for i in HIT:k+=[(i,-.17),(i+1.5,.07 if i<22 else .0)]
  return keys(f,k+[(26,.05),(29,-.02),(33,0)])
 def pose(f):
  y=pull(f);D={'root':I4,'plunger':Matrix.Translation((0,y,0)),'spring':about((0,.34,.36),scl(1,max(.3,1-y/.40),1))}
  k=[(1,-6),(8.5,-12)]
  for i in HIT:k+=[(i,48),(i+1.5,-6 if i<22 else 20)]
  a=keys(f,k+[(27,-12),(33,-6)])
  D['flip_L']=about(h['flip_L'][0],rot('Y',-a));D['flip_R']=about(h['flip_R'][0],rot('Y',a))
  for i in range(5):
   turns=(0,1,2,3,5)[i];D['reel_%d'%(i+1)]=about(h['reel_%d'%(i+1)][0],rot('X',360*turns*smoothstep(8,31,f)))
  move(rig,D)
 clip(rig,'Machine_Fire',N,pose,1);rest(rig);pose(1);return root
def build_pinball(layout=True):
 out={}
 for n,fn,p in(('01 Boing the ball',boing,(0,0,2)),('02 Bonk the board',bonk,(6,0,1)),('03 Ball kid',kid,(10,0,0)),('04 Pinball machine for the roof',machine,(13,0,0))):
  collection(n);r=fn();out[r.name]=r
  if layout:r.location=p
 return out
LODS={'BallKid_Mesh':(.34,.16)}
