# The balloon seller, his hat, his sign and his eight balloons. d is the distance: 0 near to 3 far. where: coast, desert or dam.
KEYS={'face':(0,0,1024,512),'torso':(0,512,512,256),'bottom':(512,512,512,256),'arm':(0,768,256,256),'skin':(256,768,256,256),'hair':(512,768,256,256),'eye':(768,768,256,256),'deck':(1024,0,512,1024),'hat':(1536,0,512,512)}
for i_,k_ in enumerate(['blush','brow','lash','white','root','gloss','trim','trim2','sole','strap','rail','fin','metal','band','flower','dark']):KEYS[k_]=(1536+128*(i_%4),512+128*(i_//4),128,128)
A_,CY_,CZ_,H_=.277,-.095,1.235,.535
def hp(x,y,v):return V((A_*x,CY_+A_*y,CZ_+H_*v))      # head space of the crowd
def bl(b,B=None):return ARM.data.bones[b]
def weights(p):
 # the crowd's weights at a place on the body, for clothes: hips and legs below, spine and chest above
 z=p.z
 if z<.74:t=smoothstep(.74,.52,z)*.62;s=max(0,min(1,.5+p.x/.24));return {'pelvis':1-t,'thigh.L':t*s,'thigh.R':t*(1-s)}
 if z<.94:t=smoothstep(.78,.94,z);return {'pelvis':1-t,'spine':t}
 t=smoothstep(.94,1.08,z);return {'spine':1-t,'chest':t}
def grid(b,rows,n,sw,uvv=None,flip=False,w=None,uspan=(0,1)):
 # rows: list of functions angle -> point, angle 0 is his back, so the middle of the picture is the front. One sheet with its picture wrapped around
 G=[]
 for r in rows:
  g=[]
  for j in range(n):p=V(r(tau*j/n));g.append(b.vt(p,w(p) if w else None))
  G.append(g)
 K=len(rows)-1;U=lambda j:uspan[0]+(uspan[1]-uspan[0])*j/n;uvv=uvv or [i/K for i in range(K+1)]
 for i in range(K):
  for j in range(n):
   q=[(G[i][j],(U(j),uvv[i])),(G[i][(j+1)%n],(U(j+1),uvv[i])),(G[i+1][(j+1)%n],(U(j+1),uvv[i+1])),(G[i+1][j],(U(j),uvv[i+1]))]
   if flip:q=q[::-1]
   b.fc([x for x,_ in q],sw,[u for _,u in q])
 return G
# ---------------------------------------------------------------- head and arms: the crowd's. The rest of him is new
def under(c,n):
 # is this part of the arm hidden by the sleeve?
 o=bl(n);a=o.tail_local-o.head_local;return (c-o.head_local).dot(a)/a.length_squared<.52
def fist(bm,gn,dl):
 # the crowd's right hand gives a surfer's greeting. His has to hold on, so it becomes a copy of the left fist, the other way round
 of=lambda f,n:all(gn[max(v[dl].items(),key=lambda q:q[1])[0]]==n for v in f.verts);L=[f for f in bm.faces if of(f,'hand.L')];bmesh.ops.delete(bm,geom=[f for f in bm.faces if of(f,'hand.R')],context='FACES')
 A,B_=bl('hand.L').matrix_local.inverted(),bl('hand.R').matrix_local;new=[f for f in bmesh.ops.duplicate(bm,geom=L)['geom'] if isinstance(f,bmesh.types.BMFace)];r,l=gn.index('hand.R'),gn.index('hand.L')
 for v in {v for f in new for v in f.verts}:p=A@v.co;p.x=-p.x;v.co=B_@p;v[dl].clear();v[dl][r]=1
 bmesh.ops.reverse_faces(bm,faces=new)
def body(d):
 src=D.objects['surfer-finn_LOD%d'%d];me=src.data.copy();ob=D.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 gn=[g.name for g in ob.vertex_groups];bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=[]
 for f in bm.faces:
  L=[(l[uv].uv.x*4096-2048,(1-l[uv].uv.y)*4096-1024) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(q for _,q in L)/len(L);key=next((k for k,(x,y,w,h) in KEYS.items() if x<=cx<x+w and y<=cy<y+h),'');c=f.calc_center_median()
  bn=[gn[max(v[dl].items(),key=lambda q:q[1])[0]] for v in f.verts]
  gone=key not in('face','skin','arm','eye','white','lash','blush') or 'board' in bn or bn[0].startswith(('thigh','calf','foot','pelvis','spine')) or (bn[0]=='chest' and c.z<1.2) or (key=='arm' and (bn[0].startswith('clavicle') or (bn[0].startswith('upperarm') and under(c,bn[0]))))
  if gone:out.append(f);continue
  for l,(a,q) in zip(f.loops,L):
   if a>=1536:a,q=1024+(a-1536)/2,(q-512)/2
   l[uv].uv=(a/2048,1-q/2048)
 bmesh.ops.delete(bm,geom=out,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
 fist(bm,gn,dl)
 # wide awake: a small iris in a lot of white
 for s in(-1,1):
  e=[v for v in {v for f in bm.faces for v in f.verts if any(X_<l[uv].uv.x*2048<1024 and 768<(1-l[uv].uv.y)*2048<1024 for l in f.loops for X_ in(768,))} if v.co.x*s>0];st=list(e);g=set(e)
  while st:
   for q in st.pop().link_edges:
    for v in q.verts:
     if v not in g:g.add(v);st.append(v)
  c=sum((v.co for v in g),V((0,0,0)))/len(g)
  for v in g:v.co=V((c.x+(v.co.x-c.x)*.70,v.co.y-.0075,c.z+(v.co.z-c.z)*.70-.004))
 for v in bm.verts:       # chubby arms
  w={gn[i]:k for i,k in v[dl].items()};q=V((0,0,0));t=sum(w.values()) or 1
  for n,k in w.items():
   s={'upperarm':1.20,'forearm':1.16}.get(n.split('.')[0]);r=v.co.copy()
   if s:o=ARM.data.bones[n];a=(o.tail_local-o.head_local).normalized();c=o.head_local+a*(v.co-o.head_local).dot(a);r=c+(v.co-c)*s
   q+=r*(k/t)
  v.co=q
 bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM;return ob
# ---------------------------------------------------------------- a round belly in a striped shirt, and trousers pulled up as far as they go
TOR=[(1.262,.112,.110,-.078),(1.232,.180,.146,-.070),(1.175,.238,.190,-.058),(1.085,.272,.246,-.062),(.985,.291,.290,-.070),(.885,.301,.314,-.070),(.785,.294,.302,-.058),(.700,.266,.262,-.040),(.625,.200,.198,-.012),(.590,.10,.10,0)]
def torso(z):return tuple(interp([(-r[0],r[k]) for r in TOR],-z) for k in(1,2,3))
def ring_(z,o=0,peak=0):
 # one row around him, o outside the shirt. peak: how far the braces pull it up in front and behind
 rx,ry,y=torso(z)
 def f(a):
  t=degrees(a)-180;k=max(exp(-((abs(t)-22)/11)**2),.7*exp(-((180-abs(t)-22)/11)**2));zz=z+peak*k;return V(((rx+o)*sin(a)*-1,y+(ry+o)*cos(a),zz))
 return f
def clothes(b,d,where):
 n=(24,15,9,6)[d];zs=[r[0] for r in TOR[:6]];zs=zs if d<2 else (zs[0],zs[2],zs[4],zs[5]) if d==2 else (zs[1],zs[3],zs[5]);z0,z1=.885,1.262
 grid(b,[ring_(z) for z in zs],n,'shirt',uvv=[(z-z0)/(z1-z0) for z in zs],w=weights)
 # trousers
 W_=.985;zs=(W_,.93,.86,.785,.70,.625,.590) if d<2 else (W_,.86,.72,.60) if d==2 else (W_,.80,.60)
 o=lambda z:.016+.012*exp(-((z-W_)/.03)**2);grid(b,[ring_(W_-.03,.004,.055)]*(d<2)+[ring_(z,o(z),.055*max(0,1-(W_-z)/.10)) for z in zs]+[lambda a:V((0,0,.575))],n,'trouser',uvv=[.97]*(d<2)+[(z-.575)/(W_-.575) for z in zs]+[0],w=weights)
 for s,k in((-1,'R'),(1,'L')):
  H,K,F=bl('thigh.'+k).head_local,bl('calf.'+k).head_local,bl('calf.'+k).tail_local;t,c='thigh.'+k,'calf.'+k
  E_=K.lerp(F,.34);P=[H+V((s*.018,0,-.015)),H.lerp(K,.45)+V((s*.012,-.004,0)),K+V((0,-.012,.03)),K.lerp(F,.14),E_];r=[.150,.146,.122,.116,.122];W=[{'pelvis':.6,t:.4},t,{t:.55,c:.45},c,c];ix=(0,1,2,3,4) if d<2 else (0,2,4)
  b.tube([P[i] for i in ix],[r[i] for i in ix],'leg',(14,9,6,4)[d],ws=[W[i] for i in ix],up=Y,cap=d>1)
  e=(F-K).normalized();b.bone=c
  if d<2:b.tube([E_-e*.040,E_-e*.040,E_+e*.018,E_+e*.018,E_-e*.03],[.118,.140,.136,.110,.066],'cuff',(14,9)[d],cap=False,up=Y)
  # socks
  if where=='coast' or d>1:b.tube([K.lerp(F,.20),K.lerp(F,.62),F-e*.01],[.072,.067,.070],'sock',(12,8,5,4)[d],ws=[c,c,'foot.'+k] if d>2 else [c,c,c],up=Y,cap=False)
  shoe(b,d,where,s,k,K,F)
 # sleeves, short and puffy
  S_,E2=bl('upperarm.'+k).head_local,bl('upperarm.'+k).tail_local;u='upperarm.'+k;v=(E2-S_).normalized()
  P=[S_+V((-s*.060,-.004,.030)),S_+V((-s*.004,0,.012)),S_.lerp(E2,.32),S_.lerp(E2,.68)];r=[.075,.106,.114,.112];ix=(0,1,2,3) if d<2 else (0,2,3)
  b.tube([P[i] for i in ix],[r[i] for i in ix],'shirt',(14,9,6,4)[d],ws=[('clavicle.'+k,{'clavicle.'+k:.4,u:.6},u,u)[i] for i in ix],up=Y,cap=d>1,uv=lambda q,w:(q*.32,w))
  if d<2:b.bone=u;c_=S_.lerp(E2,.68);b.tube([c_-v*.024,c_-v*.022,c_+v*.018,c_+v*.018,c_-v*.02],[.106,.124,.122,.100,.070],'collar',(14,9)[d],cap=False,up=Y)
 collar(b,d,where)
def shoe(b,d,where,s,k,K,F):
 b.bone='foot.'+k;m=T((s*.226,-.060,.050),(0,0,s*17));e=(F-K).normalized();n=(14,9,6,4)[d]
 if d==3:b.on(m);b.ball((0,-.06,.03),(.12,.22,.09),'shoe',5,3);b.M=b.stack.pop();return
 if where!='coast' and d<2:     # boots up to the trousers
  c='calf.'+k;b.tube([K.lerp(F,.42),K.lerp(F,.45),K.lerp(F,.75),F,F-Z*.06],[.082,.098,.088,.092,.095],['shoelt','shoe','shoe','shoe'],n,up=Y,ws=[c,c,c,'foot.'+k,'foot.'+k],cap=True)
 b.on(m)
 if where=='desert':
  b.ball((0,-.040,.030),(.100,.175,.082),'shoe',n,n_(7,d,3),k=.95);b.tube([(0,-.12,.022),(0,-.215,.030),(0,-.290,.060)],[(.085,.058),(.058,.042),(.012,.012)],'shoe',n_(10,d,5),sm=2 if d==0 else 0,up=Z)
  b.loft([((0,-.060,z),X*.106*q,Y*.190*q) for z,q in((-.046,.96),(-.044,1),(-.022,1),(-.020,.9))],'sole2',n,k=.85);b.box((.115,.085,.05),'sole2',.008 if d==0 else 0,T((0,.075,-.028)),1)
  if d==0:b.prism(star(.030,.45,6),.010,'clip',None,0,T((0,.150,.060),(0,0,0))@frame(X,Z,-Y))
 else:
  b.ball((0,-.105,.030),(.112,.140,.080),'shoe',n,n_(8,d,3),k=.95)              # a big round toe cap
  b.ball((0,.004,.036),(.102,.112,.090),'shoelt' if where=='coast' else 'shoe',n,n_(7,d,3),k=.92);b.loft([((0,-.066,z),X*.126*q,Y*.206*q) for z,q in((-.062,.95),(-.058,1),(-.018,1),(-.014,.9))],'sole2',n,k=.85)
  if where=='coast' and d<2:
   b.lathe([(.074,.0),(.084,.012),(.084,.036),(.070,.046)],'shoe',n,T((0,.036,.085),(-6,0,0)),cap=False)
   if d==0:
    for y,z in((-.020,.128),(-.052,.126)):b.tube([(-.052,y,z-.016),(0,y-.004,z),(.052,y,z-.016)],.009,'white',5,ends=True)
    for q in(-1,1):b.tube([(0,-.036,.134),(q*.045,-.030,.158),(q*.070,-.034,.132),(q*.020,-.040,.134)],.0075,'white',5,sm=2)
 b.M=b.stack.pop()
def collar(b,d,where):
 b.bone='chest'
 if d>2:return
 if where=='desert':       # a neckerchief
  b.loft([((0,-.074,1.215),X*.200,Y*.172),((0,-.076,1.245),X*.196,Y*.170),((0,-.080,1.285),X*.150,Y*.140),((0,-.080,1.290),X*.11,Y*.11)],'tie',n_(20,d,7),cap=False)
  if d<2:b.prism([(-.165,.045),(.165,.045),(.0,-.185)],.020,'tie',None,.005 if d==0 else 0,T((0,-.262,1.180),(-16,0,0))@frame(X,Z,-Y));b.ball((.0,.120,1.245),(.045,.035,.035),'tiedk',n_(9,d,5),5)
  if d==0:[b.ball((x,-.262-.012-(1.18-z)*.28,z),(.014,.006,.014),'tiedk',6,4) for x,z in((-.09,1.19),(0,1.19),(.09,1.19),(-.045,1.135),(.045,1.135),(0,1.075))]
  return
 b.loft([((0,-.074,1.218),X*.190,Y*.164),((0,-.074,1.232),X*.196,Y*.172),((0,-.080,1.288),X*.142,Y*.138),((0,-.080,1.290),X*.11,Y*.11)],'collar',n_(20,d,7),cap=False)
 c=V((0,-.268,1.185))
 if where=='dam':       # his bow tie is a washing-up sponge
  if d<2:b.box((.235,.055,.105),'tie',.014 if d==0 else 0,Matrix.Translation(c)@T(r=(8,0,-4)),1);b.box((.235,.020,.105),'tiedk',.005 if d==0 else 0,Matrix.Translation(c+V((0,.034,.004)))@T(r=(8,0,-4)),1);b.box((.050,.085,.118),'collar',.012 if d==0 else 0,Matrix.Translation(c+V((0,.006,0)))@T(r=(8,0,-4)),1)
  else:b.box((.25,.07,.11),'tie',0,Matrix.Translation(c),1)
  return
 for s in(-1,1):b.tube([c+V((s*.012,0,0)),c+V((s*.075,-.010,.006)),c+V((s*.150,.004,.010)),c+V((s*.168,.012,.012))],[(.024,.022),(.052,.036),(.074,.034),(.060,.014)],'tie',n_(10,d,4),up=Y,sm=2 if d==0 else 0,k=.85)
 if d<2:b.ball(c+V((0,-.012,0)),(.034,.032,.040),'tiedk',n_(9,d,5),n_(6,d,4),k=.8)
def head(b,d,where):
 b.bone='head';H=V((0,-.045,1.56))
 if d<2:
  # combed flat with a lot of water this morning. A smooth cap down to the neck, thick strands at the back, and side whiskers
  b.ball(H+V((0,.046,-.005)),(.296,.262,.285),'hair',n_(18,d,8),n_(8,d,4),z0=.27,k=.90)
  for i in range((9,0)[d]):
   a=radians(-84+21*i);x,y=sin(a),cos(a);b.tube([(x*.268,.000+y*.240,1.70),(x*.300,.006+y*.268,1.56),(x*.296,.006+y*.262,1.455),(x*(.272-.02*(i%2)),.006+y*.240,(1.375 if 1<i<7 else 1.43)-.018*(i%2))],[(.020,.012),(.056,.026),(.052,.028),(.014,.012)],('hair','hairlt')[i%3==1],5,up=V((x,y,0)),sm=1,ends=False)
  for s in(-1,1):b.tube([(s*.256,-.150,1.69),(s*.276,-.158,1.60),(s*.280,-.168,1.50),(s*.274,-.180,1.435),(s*.266,-.190,1.405)],[(.036,.018),(.040,.022),(.042,.024),(.036,.020),(.010,.008)],'hair',n_(9,d,5),up=X,sm=2 if d==0 else 0)
  b.tube([(.150,-.300,1.738),(.040,-.338,1.735),(-.085,-.326,1.728),(-.160,-.292,1.700)],[(.018,.018),(.036,.030),(.034,.028),(.006,.006)],'hairlt',n_(8,d,4),up=Z,sm=2 if d==0 else 0)
 else:b.ball(H+V((0,.045,-.02)),(.375,.290,.265),'hair',(9,6)[d-2],(5,3)[d-2])
 if d<3:       # brows: oh no
  for s in(-1,1):Q=[hp(s*x,y,v) for x,y,v in((.105,-1.0,.905),(.26,-1.01,.880),(.44,-.955,.830),(.61,-.835,.765),(.70,-.73,.715))];b.tube(Q if d<2 else Q[::2],[(.014,.010),(.026,.018),(.027,.018),(.020,.014),(.005,.005)] if d<2 else [(.026,.018)]*3,'brow',n_(8,d,4),up=Z,sm=2 if d==0 else 0)
 if d==0:       # sweat
  for x,y,z,r in((.262,-.215,1.655,.024),(-.250,-.245,1.600,.019),(-.222,-.290,1.690,.015)):b.lathe([(0,-r),(r*.72,-r*.7),(r,0),(r*.72,r*.8),(r*.25,r*1.9),(0,r*2.5)],'sweat',8,T((x,y,z),(12,8 if x<0 else -8,0)),cap=False)
def braces(b,d,where):
 # his braces run from the front of his trousers over his shoulders and cross behind him. They stay on his chest whatever his arms do
 def front(s,x,z,o=.03):rx,ry,y=torso(z);q=min(x/(rx+o),.98);return V((s*x,y-(ry+o)*sqrt(1-q*q),z))
 for s,k,h in((-1,'R',V((-.478,-.392,1.205))),(1,'L',V((.402,-.300,1.0)))):
  rx,ry,y=torso(.985);a=radians(22);c=V((s*(rx+.03)*sin(a),y-(ry+.03)*cos(a),1.012));w={'spine':.6,'chest':.4}
  top=V((s*.108,-.055,1.292)) if d<2 else V((s*.105,.055,1.262));P=[c,front(s,.128,1.10),front(s,.130,1.185),front(s,.108,1.262,.022),top] if d<2 else [c,front(s,.130,1.185),top] if d==2 else [c,top]
  b.tube(P,[(.028,.008)]*len(P) if d<3 else [(.035,.012)]*2,'brace',4 if d else 6,ws=[w]+[{'spine':.3,'chest':.7}]*(len(P)>3)+['chest']*(len(P)-1-(len(P)>3)),up=-Y,cap=False)
  if d<2:b.bone=w;b.box((.060,.020,.050),'clip',.006 if d==0 else 0,Matrix.Translation(c+V((0,.0,-.018))),1)
  # the strings, wound around his hands twice. He is not letting go
  if d<2:b.bone='hand.'+k;H=bl('hand.'+k);v=(H.tail_local-H.head_local).normalized();[b.ring((0,0,q),(.074,.063),.0095,'string',n_(11,d,6),3,M=aim(h-v*.055,v)) for q in((-.030,.026) if d==0 else (.02,))]
  if d<3:     # and behind him they cross
   rx,ry,y=torso(.99);P=[V((s*(rx+.024)*sin(a),y+(ry+.026)*cos(a),1.005)),V((s*.028,.215,1.105)),V((-s*.060,.155,1.185)),V((-s*.105,.055,1.262)),V((-s*.108,-.055,1.292))][:5 if d<2 else 4];b.tube(P,[(.028,.007)]*len(P),'brace',4 if d else 6,ws=[w,{'spine':.3,'chest':.7},'chest','chest','chest'][:len(P)],up=Y,cap=False,sm=2 if d==0 else 0)
def pouch(b,d):
 # his money pouch. A moth lives in it
 if d>1:return
 b.bone='pelvis';c=V((.205,-.345,.815));b.on(Matrix.Translation(c)@T(r=(-8,0,34)));n=n_(14,d,7)
 b.lathe([(0,-.115),(.070,-.108),(.118,-.060),(.108,.000),(.062,.048),(.056,.060),(.088,.098)],'leather',n+3 if d==0 else n,T(s=(1,.80,1)),cap=False);b.lathe([(.088,.098),(.050,.062),(.045,.03),(0,.020)],'leatherin',n,T(s=(1,.80,1)),cap=False);b.ring((0,0,.055),(.066,.054),.011,'clip',n,5)
 b.box((.05,.045,.10),'leather',.008 if d==0 else 0,T((0,.075,.055),(14,0,0)),1)
 M=T((.0,-.055,.235),(-10,18,0),1.75);b.tube([(0,0,.03),(.022,-.03,.12),(0,-.055,.225)],.0035,'mothdk',3);b.on(M);b.ball((0,0,0),(.014,.014,.034),'moth',n_(7,d,4),4);b.ball((0,-.004,.034),(.014,.014,.013),'mothdk',6,4)
 if d==0:[b.tube([(0,-.004,.040),(s*.014,-.010,.064),(s*.030,-.012,.076)],.0025,'mothdk',3) for s in(-1,1)]
 for s in(-1,1):b.on(T((s*.006,.004,.006),(0,0,s*26)));Q=[(0,.012),(s*.052,.050),(s*.074,.018),(s*.050,-.012),(s*.040,-.045),(0,-.022)];b.prism(Q,.004,'mothart',None,0,frame(X,Z,-Y),art=('mothart',min(0,s*.074),-.045,max(0,s*.074),.050));b.M=b.stack.pop()
 b.M=b.stack.pop();b.M=b.stack.pop()
def apron(b,d):
 # the dam: he came straight from the kitchen
 n=(9,6,3,2)[d];zs=(1.135,1.05,.95,.86,.77,.68,.60) if d<2 else (1.13,.88,.62);hw=lambda z:interp([(-1.14,.36),(-1.0,.50),(-.9,.86),(-.58,.95)],-z);G=[]
 for z in zs:
  rx,ry,y=torso(max(z,.70));o=interp([(-1.14,.030),(-1.05,.046),(-1.0,.062),(-.9,.052),(-.58,.050)],-z) if d<2 else .06;g=[]
  for i in range(n+1):a=(2*i/n-1)*hw(z);p=V(((rx+o)*sin(a),y-(ry+o)*cos(a)-.02*smoothstep(.75,.58,z),z));w=weights(p);g.append((b.vt(p,w),i/n,(z-zs[-1])/(zs[0]-zs[-1])))
  G.append(g)
 for i in range(len(zs)-1):
  for j in range(n):q=[G[i+1][j],G[i+1][j+1],G[i][j+1],G[i][j]];b.fc([x for x,_,_ in q],'apron',[(u,v) for _,u,v in q])
# ---------------------------------------------------------------- the hat. A mesh of its own, because at the end it comes down after him
HAT=T((0,-.030,1.738),(-13,0,5))
def hat(d,where,bone='head',name='seller-hat'):
 b=B();b.bone=bone;b.on(HAT);n=(30,15,9,6)[d]
 if where=='desert':
  R_=(.285,.36,.46,.50) if d<2 else (.285,.49);up=lambda r,a:.135*max(0,(r-.30)/.20)**1.6*abs(sin(a))**2.2-.045*((r-.285)/.215)*abs(cos(a))**2
  P=lambda r,dz=0:(lambda a:V((r*sin(a)*(1-.10*((r-.285)/.215)),-r*cos(a)*1.02,up(r,a)+dz)));t=.012;grid(b,[P(r,t) for r in R_]+[P(R_[-1]+.006)]*(d<2)+[P(r,-t) for r in R_[::-1]],n,'straw',flip=False)
  C_=[(1.0,-.02),(1.0,.09),(.93,.19),(.80,.255),(.42,.262),(0,.225)] if d<2 else [(1,0),(.88,.22),(0,.23)]
  grid(b,[(lambda q,z:(lambda a:V((.290*q*sin(a)*(1-.16*(z>.15)*abs(cos(a))),-.292*q*cos(a),z-(.035*(z>.2)*abs(cos(a))**3)))))(q,z) for q,z in C_],n,'crown')
  if d<3:grid(b,[(lambda q,z:(lambda a:V((.290*q*sin(a),-.292*q*cos(a),z))))(q,z) for q,z in((1.02,.012),(1.05,.018),(1.045,.066),(1.0,.074))],n,'bandart')
  if d==0:b.prism(star(.046,.45,5),.012,'clip',None,0,T((0,-.318,.045))@frame(X,Z,-Y))
  if d<2:b.tube([(.272,.12,.05),(.330,.17,.17),(.300,.24,.32),(.24,.27,.40)],[(.006,.010),(.004,.040),(.004,.045),(.002,.006)],'tie',5,sm=2 if d==0 else 0,up=X)
 elif where=='dam':       # a washing-up bowl
  pr=[(.292,-.02),(.300,.05),(.292,.17),(.272,.200),(0,.208)] if d<2 else [(.300,0),(.28,.20),(0,.208)];b.lathe(pr,'crown',n,cap=False)
  b.lathe([(.292,-.028),(.36,-.030),(.415,-.018),(.420,.004),(.405,.018),(.36,.012),(.296,.012)] if d<2 else [(.29,-.02),(.42,-.01),(.29,.015)],'straw',n,cap=False)
  if d<2:b.lathe([(.055,.206),(.058,.216),(.030,.218),(.026,.209),(0,.209)],'white',n_(14,d,7),cap=False)
  if d<2:
   for s in(-1,1):b.tube([(s*.36,-.085,.010),(s*.445,-.070,.020),(s*.455,.070,.020),(s*.36,.085,.010)],[(.020,.012)]*4,'straw',n_(6,d,4),sm=1 if d==0 else 0,up=Z)
  if d==0:       # it was still in use
   for a,r,z,q in((.6,.20,.215,.050),(1.15,.255,.200,.036),(.1,.245,.205,.032),(.75,.27,.175,.026),(-2.2,.22,.212,.040),(-1.8,.265,.195,.028)):b.ball((r*sin(a),-r*cos(a),z),q,'white',7,4)
 else:
  B_=.430;t=.015;rs=(.285,.36,B_-.012) if d<2 else (.285,B_)
  C=lambda r,z:(lambda a:V((r*sin(a),-r*cos(a),z)));grid(b,[C(r,t) for r in rs]+[C(B_,0)]*(d<2)+[C(r,-t) for r in rs[::-1]],n,'straw')
  grid(b,[C(r,z) for r,z in([(.290,-.02),(.291,.10),(.286,.192),(.274,.204),(.14,.208),(0,.208)] if d<2 else [(.291,-.0),(.284,.205),(0,.207)])],n,'crown')
  if d<3:grid(b,[C(r,z) for r,z in((.292,.016),(.301,.020),(.299,.100),(.288,.104))],n,'bandart')
  if d<2:       # the ends of the ribbon
   b.on(T((.300,.0,.058),(0,0,0)));b.box((.030,.060,.080),'band',.008 if d==0 else 0,None,1);[b.prism([(-.020,.0),(.030,.0),(.034,-.110),(.007,-.085),(-.022,-.112)],.010,'band',None,0,T((.012,s*.020,-.01),(s*14,0,0))@frame(Y,Z,X)) for s in(-1,1)];b.M=b.stack.pop()
 b.M=b.stack.pop();return b.make('%s_LOD%d'%(name,d),None,rig=ARM,sharp=50)
# ---------------------------------------------------------------- what hangs on the bone board: two bundles of string, one for each hand
GRIP=V((.415,-.300,1.0));GRIP_R=V((-.505,-.300,1.0));MID=(GRIP+GRIP_R)/2
# middle of every balloon above the point between his hands, in the order in which they pop. Worked out so that no two press into each other much and the rest stays balanced at every number
SPOT=[(.061,.499,3.171),(-.738,-.598,2.287),(.423,-.325,3.190),(.278,.908,2.307),(.314,-.897,2.422),(-.771,.519,2.270),(.929,.033,2.270),(-.501,-.203,3.153)]
HAND=[-1,-1,1,1,1,-1,1,-1]       # which hand holds the string, 1 is his left
def lean(i):
 # which way balloon i stands: mostly up, a little along its string and away from the middle
 x,y,_=SPOT[i-1];g=GRIP if HAND[i-1]>0 else GRIP_R;return ((MID+V(SPOT[i-1])-g).normalized()*.55+Z*.45+V((x,y,0))*.10).normalized()
def neck(i):return MID+V(SPOT[i-1])-lean(i)*.60
def sign(d,where):
 # hangs on the last balloon, so it stays until the end
 b=B();b.bone='board';c=MID+V((0,-.060,1.205));b.on(Matrix.Translation(c)@T(r=(0,-2.5,0)));w,h=.54,.236;b.prism([(-w,-h),(w,-h),(w,h),(-w,h)],.030,'sign','wood',.008 if d==0 else 0,frame(X,Z,-Y),art=('sign',-w,-h,w,h))
 M=b.M.copy();b.M=b.stack.pop()
 if d<3:
  for s,g in((-1,GRIP_R),(1,GRIP)):
   p,q=M@V((s*(w-.05),0,-h+.03)),M@V((s*(w-.05),0,h-.03));r=(.0075,.011,.014)[d];b.tube([g,p],r,'string',3,cap=False);b.tube([q,neck(8)],r,'string',3,cap=False)
   if d<2:
    for x in(p,q):b.ball(x+V((0,-.0,0)),(.022,.030,.022),'string',n_(7,d,4),4)
 return b.make('seller-sign_LOD%d'%d,None,rig=ARM,sharp=50)
PROF=[(.012,-.012),(.095,.062),(.235,.205),(.360,.385),(.432,.575),(.450,.715),(.425,.860),(.335,.985),(.185,1.062),(0,1.085)]
def balloon(d,i,where):
 # number i from 1 to 8, with its string
 b=B();b.bone='board';c=MID+V(SPOT[i-1]);g=GRIP if HAND[i-1]>0 else GRIP_R;R_='bal%d'%i;v=lean(i);rs=(.0075,.011,.015,.020)[d]
 if where=='desert':tail=animal(b,d,i,c,R_)
 elif where=='dam':tail=glove(b,d,i,c,v,R_)
 else:
  M=aim(c-v*.60,v,Y);b.on(M@T(r=(0,0,(40,-25,15,160,-12,35,-20,8)[i-1])));n=(18,11,8,6)[d];pr={0:PROF,1:[PROF[k] for k in(0,2,4,6,8,9)],2:[(0,0)]+[PROF[k] for k in(3,5,7,9)],3:[(0,0),(.43,.48),(.38,.90),(0,1.085)]}[d]
  L=[0]
  for (a,z),(e,f) in zip(pr,pr[1:]):L.append(L[-1]+hypot(a-e,z-f))
  n+=n%2;G=[[b.vt((-r*cos(tau*j/n),-r*sin(tau*j/n),z)) for j in range(n)] if r else [b.vt((0,0,z))] for r,z in pr];h=n//2
  for k in range(len(pr)-1):
   for j in range(n):
    j2=(j+1)%n;u0=(j%h)/h;u1=u0+1/h;um=(u0+u1)/2;lo,hi=L[k]/L[-1],L[k+1]/L[-1];A_,B_=G[k],G[k+1]
    q=([(A_[j],(u0,lo)),(A_[j2],(u1,lo))] if len(A_)>1 else [(A_[0],(um,0))])+([(B_[j2],(u1,hi)),(B_[j],(u0,hi))] if len(B_)>1 else [(B_[0],(um,1))])
    b.fc([x for x,_ in q],R_,[y for _,y in q])
  if d<2:b.lathe([(.030,.012),(.052,-.040),(.040,-.046),(.012,-.010)],R_,n_(10,d,6),cap=False,uv=lambda x,y:(x,.03))
  b.M=b.stack.pop();tail=c-v*.60
 b.tube([g,tail],rs,'string',3,cap=False);return b.make('balloon_%d_LOD%d'%(i,d),None,rig=ARM,sharp=60)
def sausage(b,d,p,q,r,sw,n=None):
 # one bubble of a balloon animal
 p,q=V(p),V(q);v=(q-p);l=v.length;v.normalize();n=n or (8,4,3,3)[d];p,q=p-v*.05,q+v*.05;l+=.10;K=[(0,0),(.74,.14),(1,.5),(.74,.86),(0,1)] if d==0 else [(0,0),(.95,.30),(.95,.70),(0,1)] if d<2 else [(0,0),(1.05,.5),(0,1)];b.tube([p+v*l*t for _,t in K],[r*k for k,_ in K],sw,n,cap=False)
KIND=['giraffe','dog','dog','cactus','flop','giraffe','dog','dog']
def animal(b,d,i,c,sw):
 k=KIND[i-1];b.on(Matrix.Translation(c)@T(r=(0,0,(72,-58,70,10,-20,-66,112,-104)[i-1]),s=1.0));S=lambda p,q,r:sausage(b,d,p,q,r*(1.35 if d>2 else 1),sw)
 if k=='flop':        # the one that didn't work out
  for p,q,r in(((-.36,0,-.10),(.10,.05,.02),.120),((.0,-.10,-.26),(.10,.08,.30),.115),((.05,0,.05),(.42,-.10,.26),.110),((-.10,.10,.12),(-.30,-.05,.42),.095),((.12,.0,-.05),(.40,.06,-.30),.090),((-.30,-.02,.30),(.0,-.12,.36),.070))[:4 if d==3 else 6]:S(p,q,r)
  if d==0:b.tube([(.40,-.10,.24),(.52,-.12,.32),(.47,-.18,.42),(.56,-.14,.50)],[.03,.022,.022,.016],sw,5,sm=1)
  tail=V((0,-.10,-.26))
 elif k=='cactus':       # asking for trouble
  S((0,0,-.46),(0,0,.02),.185);S((0,0,-.02),(0,0,.46),.180)
  for s,z in((1,-.08),(-1,.06)):
   if d<3:S((s*.12,0,z),(s*.36,0,z+.01),.095)
   S((s*.34,0,z-.03),(s*.35,0,z+.32),.100)
  if d<2:[b.ball((.05*cos(a),.05*sin(a),.46),(.05,.05,.035),'bal3',n_(7,d,4),4) for a in(0,2.1,4.2)]
  tail=V((0,0,-.46))
 else:
  g=k=='giraffe';nk=.62 if g else .24;zz=-.22 if g else -.10;L=.34;B_=(.0,-.21,zz),(.0,.21,zz)
  S(*B_,.125)
  for y in(-.20,.22):
   for s in(-1,1):
    if d<3 or s==1:S((s*.035,y,zz-.04),(s*.120,y+(.03 if y>0 else -.03),zz-.04-L),.082)
  T_=V((0,-.25,zz+.03));N_=T_+V((0,-.10,nk));S(T_,N_+(V((0,-.12,.04)) if d>2 else V((0,0,0))),.085 if d<3 else .11)
  if d<3:S(N_+V((0,.04,.0)),N_+V((0,-.27,-.03)),.088)
  if d<3:[S(N_+V((s*.02,0,.02)),N_+V((s*.130,.045,.20 if not g else .13)),.062 if not g else .045) for s in(-1,1)]
  if d<3:S((0,.22,zz+.04),(0,.36,zz+(.30 if not g else .10)),.055)
  if d==0:b.ball(N_+V((0,-.285,-.03)),.022,sw,6,4)
  tail=V((0,0,zz-.10))
 t=b.M@tail;b.M=b.stack.pop();return t
def glove(b,d,i,c,v,sw):
 # a washing-up glove, blown up until it looks surprised. Each one waves a little differently
 q=random.Random(i*7);s=1 if i%2 else -1;v=(v+Z*.7).normalized();b.on(aim(c-v*.46,v,Y)@T(r=(0,0,(10,-30,20,170,-8,150,-22,12)[i-1])));n=(12,8,5,4)[d];tl=(8,-14,16,-6,12,-16,-10,6)[i-1]
 b.lathe([(.030,0),(.110,.030),(.128,.085),(.118,.120),(.170,.180),(.290,.330),(.325,.470),(.280,.600),(.120,.680),(0,.690)] if d==0 else [(.03,0),(.12,.06),(.31,.38),(.27,.60),(0,.69)] if d<2 else [(0,0),(.32,.38),(.28,.60),(0,.69)] if d<3 else [(0,0),(.33,.46),(0,.72)],sw,n,T(s=(1,.80,1)),cap=False)
 if d==0:b.ring((0,0,.012),.030,.018,sw,8,3)
 # four fingers and a thumb
 for k,(x,a,l,r) in enumerate(((-.235,-24,.33,.082),(-.085,-8,.41,.088),(.075,7,.40,.088),(.225,23,.31,.080))):
  if d==3 and k in(1,):continue
  a+=tl*.5+q.uniform(-4,4);p=V((x,0,.555-abs(x)*.30));u=V((sin(radians(a)),q.uniform(-.10,.06),cos(radians(a))));m=(7,5,3,3)[d];b.tube([p-u*.05,p+u*l*.55,p+u*l*.84,p+u*(l*.98),p+u*(l+.025)] if d==0 else [p,p+u*l*.74,p+u*(l+.02)] if d<3 else [p,p+u*(l+.02)],[r*.94,r*1.03,r*.90,r*.52,0] if d==0 else [r,r*1.05,0] if d<3 else [r*1.3,0],sw,m,up=Y,cap=False)
 u=V((s*.90,0,.44)).normalized();p=V((s*.22,0,.34));m=(7,5,3,3)[d];b.tube([p,p+u*.15,p+u*.26,p+u*.325,p+u*.35] if d==0 else [p,p+u*.25,p+u*.35] if d<3 else [p,p+u*.36],[.090,.096,.082,.046,0] if d==0 else [.10,.095,0] if d<3 else [.12,0],sw,m,up=Y,cap=False)
 t=b.M@V((0,0,0));b.M=b.stack.pop();return t
def popped(i,d):
 # what is left of balloon i: torn pieces of rubber, flying apart. No skeleton, the origin is where its middle was
 b=B();q=random.Random(i*11+3);sw='pop%d'%i;m=9 if d==0 else 5
 for k in range(m):
  z=1-2*(k+.5)/m;a=k*2.4+i;h=sqrt(1-z*z);v=V((h*cos(a),h*sin(a),z));l=q.uniform(.12,.20);w=q.uniform(.07,.12);M=aim(v*q.uniform(.34,.52),(v+V((q.uniform(-.5,.5),q.uniform(-.5,.5),q.uniform(-.3,.5)))).normalized())@T(r=(q.uniform(-50,50),0,q.uniform(0,360)));Q=[(-w*.5,-l*.7),(w*.2,-l*.95),(w*.75,-l*.3),(w*.45,l*.35),(w*.05,l*1.05),(-w*.35,l*.45),(-w*.9,l*.1)]
  v0=len(b.v);b.prism(Q[::1 if d==0 else 2],.012,sw,None,0,M)
  if d==0:
   for x in range(v0,len(b.v)):       # curled up like a peel
    p=M.inverted()@b.v[x];p.z+=4.5*p.y*p.y;b.v[x]=M@p
 b.on(T((0,0,-.46),(20,0,0)));b.lathe([(.012,.05),(.050,-.01),(.020,-.03)],sw,6,cap=False);b.M=b.stack.pop();return b.make('balloon_pop_%d_LOD%d'%(i,d),None,sharp=50)
# ---------------------------------------------------------------- him
def thinner(ob,k):
 # fewer triangles, most of them kept in the face
 if k>=1:return
 me=ob.data;g=ob.vertex_groups.new(name='thin');[g.add([v.index],.25 if v.co.y<-.2 and v.co.z>1.24 and abs(v.co.x)<.25 else 1,'REPLACE') for v in me.vertices];bpy.context.view_layer.objects.active=ob;ob.hide_set(False);m=ob.modifiers.new('d','DECIMATE');bpy.ops.object.modifier_move_to_index(modifier='d',index=0);m.vertex_group='thin';m.ratio=k;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['thin'])
def count(b):return sum(len(f)-2 for f in b.f)
THIN={'coast':(1,.85,.93,.94),'desert':(1,.86,.90,.90),'dam':(1,.86,.88,.88)}       # how much of the clothes is left at each distance
def seller(d,where):
 b=B();clothes(b,d,where);n0=count(b);head(b,d,where);n1=count(b);braces(b,d,where);n2=count(b);pouch(b,d);n3=count(b)
 if where=='dam':apron(b,d)
 print('RESULT clothes %d head %d braces %d pouch %d apron %d'%(n0,n1-n0,n2-n1,n3-n2,count(b)-n3))
 g=b.make('g',None,rig=ARM,sharp=60);h=body(d);thinner(h,(.86,.80,.80,1)[d]);thinner(g,THIN[where][d]);return one('surfer-seller_LOD%d'%d,[h,g])
