# The worried mum, what she carries, and the gear she puts on others. d is the distance: 0 near to 3 far. where: coast, desert or dam.
# ---------------------------------------------------------------- her body: the crowd's, but sturdy
KEYS={'face':(0,0,1024,512),'torso':(0,512,512,256),'bottom':(512,512,512,256),'arm':(0,768,256,256),'skin':(256,768,256,256),'hair':(512,768,256,256),'eye':(768,768,256,256),'deck':(1024,0,512,1024),'hat':(1536,0,512,512)}
for i_,k_ in enumerate(['blush','brow','lash','white','root','gloss','trim','trim2','sole','strap','rail','fin','metal','band','flower','dark']):KEYS[k_]=(1536+128*(i_%4),512+128*(i_//4),128,128)
AXIS={'upperarm':1.36,'forearm':1.24,'thigh':1.42,'calf':1.38,'neck':1.14,'clavicle':1.10}
def grown(p,w):
 # where a point of the crowd's body goes on hers. w: bone -> weight, blended like the skeleton does it
 q=V((0,0,0));t=sum(w.values()) or 1
 for b,k in w.items():
  n=b.split('.')[0]
  if n in('pelvis','spine','chest'):
   z=p.z;fx=interp([(.60,1.52),(.76,1.58),(.92,1.46),(1.08,1.42),(1.20,1.12),(1.30,1.0)],z);y=p.y
   y=y*interp([(.6,1.36),(.76,1.46),(.95,1.42),(1.1,1.24),(1.25,1.0)],z)-(.066*exp(-((z-1.065)/.080)**2)+.040*exp(-((z-.88)/.09)**2) if p.y<0 else -.030*exp(-((z-.74)/.09)**2))*min(1,abs(p.y)/.1);r=V((p.x*fx,y,z))
  elif n in AXIS:
   o=ARM.data.bones[b];a=o.tail_local-o.head_local;a.normalize();c=o.head_local+a*(p-o.head_local).dot(a);r=c+(p-c)*AXIS[n]
  else:r=p.copy()
  q+=r*(k/t)
 return q
def weights(b,p):
 # the crowd's weights at a place on the body, for clothes: hips and legs below, spine and chest above
 z=p.z
 if z<.74:t=smoothstep(.74,.48,z)*.72;s=max(0,min(1,.5+p.x/.24));return {'pelvis':1-t,'thigh.L':t*s,'thigh.R':t*(1-s)}
 if z<.94:t=smoothstep(.78,.94,z);return {'pelvis':1-t,'spine':t}
 t=smoothstep(.94,1.08,z);return {'spine':1-t,'chest':t}
def body(d,where):
 src=D.objects['surfer-june_LOD%d'%d];me=src.data.copy();ob=D.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 gn=[g.name for g in ob.vertex_groups];bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=[];dam=where=='dam'
 for f in bm.faces:
  L=[(l[uv].uv.x*4096,(1-l[uv].uv.y)*4096-2048) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(q for _,q in L)/len(L);key=next((k for k,(x,y,w,h) in KEYS.items() if x<=cx<x+w and y<=cy<y+h),'');c=f.calc_center_median()
  wn=[max(v[dl].items(),key=lambda q:q[1]) for v in f.verts];bn=[gn[i] for i,_ in wn]
  gone=key in('hair','root','gloss','deck','rail','fin','hat','band','flower','strap') or all(b=='board' for b in bn) or (key=='brow' and c.z>1.55)
  gone=gone or (bn[0]=='head' and abs(c.x)>.236 and key in('skin','blush','white')) or (key=='trim' and c.z<.2)
  gone=gone or (key in('bottom','torso') and .70<c.z<.83 and d<2)
  if d<2:gone=gone or (key=='trim' and bn[0].startswith('forearm')) or (key=='skin' and c.z<.13 and c.y<-.125)
  if dam:
   gone=gone or key in('bottom',) or (key in('sole','trim')) or (key=='torso' and c.z<1.15) or (c.z<.33 and key=='skin') or (key=='arm' and bn[0].startswith(('upperarm','clavicle')) and d<2) or (key=='trim' and c.z<.2)
  if gone:out.append(f);continue
  for l,(a,q) in zip(f.loops,L):
   if a>=1536:a,q=1024+(a-1536)/2,(q-512)/2
   l[uv].uv=(a/2048,1-q/2048)
 bmesh.ops.delete(bm,geom=out,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
 for v in bm.verts:v.co=grown(v.co,{gn[i]:w for i,w in v[dl].items()})
 bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM
 if d in(1,2):thinner(ob,(0,.86,.72)[d])
 return ob
def thinner(ob,k):
 # fewer triangles, most of them kept in the face
 me=ob.data;gn=[g.name for g in ob.vertex_groups];g=ob.vertex_groups.new(name='thin');[g.add([v.index],.25 if v.co.y<-.2 and v.co.z>1.35 and abs(v.co.x)<.25 else 1,'REPLACE') for v in me.vertices];bpy.context.view_layer.objects.active=ob;ob.hide_set(False);m=ob.modifiers.new('d','DECIMATE');bpy.ops.object.modifier_move_to_index(modifier='d',index=0);m.vertex_group='thin';m.ratio=k;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['thin'])
 for v in me.vertices:
  q=sorted(((a.weight,a.group) for a in v.groups),reverse=True);t=sum(w for w,_ in q[:4]) or 1
  for w,i in q[4:]:ob.vertex_groups[i].remove([v.index])
  for w,i in q[:4]:ob.vertex_groups[i].add([v.index],w/t,'REPLACE')
# ---------------------------------------------------------------- the hat, as big as a satellite dish
HAT=T((0,-.030,1.755),(-15,0,2));BRIM=.88
def dish(r,a,where):
 # height of the brim. It curls up at the edge like a dish, waves a little, and hangs down behind
 t=max(0,(r-.31)/(BRIM-.31));f=-cos(a)       # a: 0 in front. f: -1 in front, 1 behind
 if where=='dam':return -.03*t+.05*t*t-(.13*t*t*max(0,f))+.012*t*sin(8*a)
 return .015*t+.070*t*t-.05*t*t*max(0,f)+.030*t*t*sin(5*a+.6)
def grid(b,rows,n,sw,closed=True,uvv=None,flip=False):
 # rows: list of functions angle -> point. One sheet with its picture wrapped around
 v0,f0=len(b.v),len(b.f);G=[[b.vt(r(tau*j/n)) for j in range(n)] for r in rows];K=len(rows)-1
 for i in range(K):
  for j in range(n):
   q=[(G[i][j],(j/n,uvv[i])),(G[i][(j+1)%n],((j+1)/n,uvv[i])),(G[i+1][(j+1)%n],((j+1)/n,uvv[i+1])),(G[i+1][j],(j/n,uvv[i+1]))]
   if flip:q=q[::-1]
   s=sw[i] if isinstance(sw,(list,tuple)) else sw;b.fc([x for x,_ in q],s,[u for _,u in q])
 return G
def hat(b,d,where):
 b.bone='head';b.on(HAT);n=(42,25,14,10)[d];P=lambda r,dz=0:(lambda a:V((r*sin(a),-r*cos(a),dish(r,a,where)+dz)));rv=lambda r:.02+.96*((r-.30)/(BRIM-.30));rs=((.30,.43,.58,.73,.85),(.30,.58,.84),(.30,.84),(.30,.85))[d]
 th=.014 if d<2 else .010
 grid(b,[P(r,th) for r in rs]+[P(BRIM)]+[P(r,-th) for r in rs[::-1]],n,'brim',uvv=[rv(r) for r in rs]+[1]+[rv(r) for r in rs[::-1]])
 # the crown, with a band and the biggest flower she could find
 m=(22,13,9,6)[d]
 if where=='dam':prof=[(.315,-.03),(.318,.07),(.300,.17),(.245,.275),(.15,.335),(0,.352)]
 else:prof=[(.318,-.03),(.322,.05),(.316,.16),(.290,.255),(.215,.315),(.10,.335),(0,.338)]
 if d==2:prof=[prof[0],prof[2],prof[-3],prof[-1]]
 if d==3:prof=[prof[0],prof[-3],prof[-1]]
 b.lathe(prof,'brim',m,cap=False,uv=lambda u,v:(u,.05+.62*v))
 if d<3:b.lathe([(.324,.015),(.340,.022),(.338,.105),(.320,.112)] if d<2 else [(.334,.01),(.332,.11)],'band',m,cap=False)
 if where!='dam':
  c=V((.200,-.244,.172));dr=V((.63,-.77,.16)).normalized();b.on(aim(c+dr*.012,dr));pn=(8,6,0,0)[d];R_=.112
  for i in range(pn):a=tau*i/pn;b.ball((R_*cos(a),R_*sin(a),.012),(.078,.050,.022),'rim',n_(8,d,4),n_(4,d,3),rot=(0,0,degrees(a)))
  b.ball((0,0,.022),(.066,.066,.036),'gold' if where!='coast' else 'red',n_(12,d,5),n_(6,d,3));b.M=b.stack.pop()
 elif d<2:      # a little plastic duck? No: a strap with a button, tied tight, because of the wind
  b.ball((0,0,.355),(.040,.040,.022),'hatdk',10,5)
 b.M=b.stack.pop()
 if d<2:
  # a ribbon under her chin. It is windy, dear
  for s in(-1,1):b.tube([(s*.300,-.075,1.70),(s*.306,-.110,1.55),(s*.285,-.170,1.38),(s*.190,-.265,1.255),(s*.050,-.315,1.205)],[(.007,.020)]*5,'band',5,sm=1,up=Y)
  c=V((0,-.330,1.200))
  if d==0:
   for s in(-1,1):b.ball(c+V((s*.062,0,.010)),(.056,.020,.034),'band',9,5,rot=(0,s*-18,0));b.tube([c,c+V((s*.035,-.012,-.05)),c+V((s*.060,-.004,-.105))],[(.012,.006),(.020,.006),(.024,.005)],'band',6,up=X)
   b.ball(c,(.022,.022,.024),'band',8,5)
# ---------------------------------------------------------------- hair, glasses, whistle, tissue
def head(b,d,where):
 b.bone='head';H=V((0,-.045,1.56))
 if d<2:
  b.ball(H+V((0,.050,.03)),(.293,.262,.268),'hair',n_(14,d,7),n_(8,d,4),z0=.22)
  # a good perm: thick curls from one temple around the back to the other
  for row,(z,k,r,m) in enumerate(((1.650,1.0,.078,10),(1.535,1.06,.088,9),(1.415,1.04,.088,8),(1.320,.90,.078,6))):
   if d==1:m=int(m*.60);r*=1.30
   for i in range(m):
    a=radians(-118+236*i/(m-1));x,y=sin(a)*.292*k,cos(a)*.262*k+.012
    if row>1 and abs(degrees(a))>104:continue
    b.ball(H+V((x,y,z-1.56+.012*((i+row)%2))),(r*(1+.10*sin(i*2.1+row)),r,r*1.02),('hair','hairlt')[(i*2+row)%5==0],n_(7,d,4),n_(4,d,3),rot=(i*33,i*57,0))
  for x,z,r in((-.205,1.700,.062),(-.110,1.728,.060),(0,1.738,.058),(.110,1.728,.060),(.205,1.700,.062)):b.ball((x,-.305+.75*x*x*1.6,z),(r*1.05,r*.72,r*.86),'hairlt' if x in(-.110,.205) else 'hair',n_(7,d,4),n_(4,d,3))
 else:b.ball(H+V((0,.055,-.02)),(.355,.295,.27),'hair',(10,6)[d-2],(6,4)[d-2])
 # brows of somebody who has already seen you fall
 if d<3:
  for s in(-1,1):
   Q=[hp(s*x,y,v) for x,y,v in((.085,-1.0,.845),(.24,-1.02,.862),(.44,-.96,.822),(.62,-.83,.760),(.755,-.67,.690))];b.tube(Q if d<2 else Q[::2],[(k*.0,k) for k in()] or [(.016,.012),(.024,.017),(.024,.016),(.017,.012),(.004,.004)] if d<2 else [(.026,.018)]*3,'brow',n_(8,d,4),up=Z,sm=2 if d==0 else 0)
 # tired lids, and the eye shadow she has worn since her own school dance
 if d<2:
  for s in(-1,1):b.lid(V((s*.104,-.268,1.542)),(.092,.108),V((s*.27,-1,.10)),Z,'lid',.52,roll=s*-9,flat=1.12,n=n_(14,d,8))
 # reading glasses, low on the nose, on a chain
 if d<2:
  for s in(-1,1):
   c=V((s*.086,-.408,1.462));dr=V((s*.16,-1,.10));k=14 if d==0 else 8;P=[]
   for i in range(k):
    a=tau*i/k;x,z=.070*cos(a),.052*sin(a);z=min(z,.016);P.append((x,z))
   M=aim(c,dr);b.tube([M@V((x if 1 else 0,z,0)) for x,z in P],0.0095,'bagin',5 if d==0 else 4,closed=True,up=-Y);E_=c+V((s*.062,.004,.014))
   b.tube([E_,E_+V((s*.055,.035,.010)),V((s*.262,-.235,1.470)),V((s*.300,-.100,1.480))],.0068,'bagin',5 if d==0 else 4)
   if d==0:
    A=V((s*.285,-.170,1.462));C_=[A,A+V((s*.025,-.045,-.085)),V((s*.262,-.150,1.285)),V((s*.190,-.030,1.232)),V((s*.09,.075,1.235))];q=catmull(C_,4)
    for i,p in enumerate(q[1:-1]):b.bone='head' if p.z>1.36 else 'neck';b.ball(p,.0105,'gold',4,2)
    b.bone='head'
  b.tube([(-.022,-.413,1.460),(0,-.424,1.468),(.022,-.413,1.460)],.0076,'bagin',5)
 # the whistle
 if d<2:
  b.bone='chest';F=-.350 if where!='dam' else -.390;P=[(s*x,y,z) for s,x,y,z in((-1,.125,.035,1.235),(-1,.135,-.120,1.235),(-1,.085,-.245,1.140),(0,0,F+.012,1.030),(1,.085,-.245,1.140),(1,.135,-.120,1.235),(1,.125,.035,1.235))];b.tube(P,.0075,'navy' if where!='desert' else 'red',4,sm=2 if d==0 else 0)
  b.on(T((0,F-.012,.985),(0,18,0)));b.lathe([(0,-.024),(.034,-.024),(.038,-.016),(.038,.016),(.034,.024),(0,.024)],'gold',n_(14,d,7),frame(X,Z,-Y),cap=False);b.box((.075,.040,.026),'gold',.006 if d==0 else 0,T((.045,0,.024)),1)
  if d==0:b.ball((0,-.026,0),(.016,.006,.016),'black',8,4);b.ring((-.045,0,.020),.014,.004,'steel',8,4,M=I4)
  b.M=b.stack.pop()
 # a tissue, always
 b.bone='hand.R'
 if d<3:
  c=V((-.500,-.462,1.275));b.on(Matrix.Translation(c)@T(r=(-8,-10,0)))
  for k in range((5,3,2)[d]):
   a=tau*k/(5,3,2)[d]+.4;u=V((cos(a),sin(a),0));l=.150+.03*sin(k*2.2);b.tube([V((0,0,-.05)),u*.028+Z*.03,u*(.062+.01*(k%2))+Z*(l*.72),u*(.085)+Z*l],[(.014,.010),(.040,.012),(.052,.009),(.014,.004)],'tissue',n_(6,d,4),up=Z.cross(u),sm=1 if d==0 else 0)
  b.M=b.stack.pop()
A_,CY_,CZ_,H_=.277,-.095,1.235,.535
def hp(x,y,v):return V((A_*x,CY_+A_*y,CZ_+H_*v))      # head space of the crowd
# ---------------------------------------------------------------- clothes
def feet(b,d,where):
 for s,n in((-1,'R'),(1,'L')):
  b.bone='foot.'+n
  if where=='dam' and d==3:
   b.bone='calf.'+n;b.tube([(s*.180,-.03,.32),(s*.205,.02,.10)],.11,'slipper',4,cap=False);b.bone='foot.'+n;b.ball((s*.235,-.10,.05),(.13,.2,.07),'slipper',5,3);continue
  if where=='dam':       # rubber boots
   K,F=ARM.data.bones['calf.'+n].head_local,ARM.data.bones['calf.'+n].tail_local;v=(F-K).normalized();m=n_(12,d,5);P=[K.lerp(F,t) for t in(.40,.43,.70,1.0)]+[F+V((0,.004,-.075))];r=[.094,.110,.098,.098,.098];b.tube(P,r,['trim','slipper','slipper','slipper'],m,up=Y,cap=True,ws=['calf.'+n]*3+['foot.'+n]*2)
   b.bone='foot.'+n;b.on(T((s*.226,-.078,.056),(0,0,s*17)));b.ball((0,-.028,.026),(.118,.200,.086),'slipper',n_(12,d,5),n_(6,d,3),k=.9);b.ball((0,-.022,-.022),(.130,.214,.034),'sole2',n_(12,d,5),(4,2,2)[d],k=.6);b.M=b.stack.pop();continue
  b.on(T((s*.226,-.060,.050),(0,0,s*17)))
  if d<3:
   # bathing slippers with a fluffy ball
   b.ball((0,-.082,.034),(.132,.148,.082),'slipper',n_(14,d,6),n_(7,d,3),k=.92)
   if d==0:b.tube([(.126*sin(a),-.070+.075*cos(a) if 0 else .006+.018*cos(a),.036+.080*cos(a)) for a in(radians(-92+184*i/10) for i in range(11))],.012,'trim',6,ends=True)
   q=[(0,-.105,.128,.040)]
   if d==0:
    for i in range(5):z=1-2*(i+.5)/5;a=i*2.4;h_=sqrt(1-z*z);b.ball((h_*cos(a)*.026,-.105+h_*sin(a)*.026,.130+z*.024),.034,'trim',5,3)
   else:b.ball((0,-.105,.128),.046,'trim',n_(8,d,4),n_(6,d,3))
  else:b.ball((0,-.06,.03),(.13,.17,.08),'slipper',5,3)
  b.M=b.stack.pop()
def skirt(b,d,where):
 # the little skirt of a sensible swimsuit
 n=(30,18,10,7)[d];rows=((.905,.300,.262,0),(.845,.336,.300,.2),(.740,.392,.350,.7),(.640,.432,.388,1),(.612,.434,.390,1));rows=rows if d<2 else rows[::2] if d==2 else (rows[0],rows[4])
 for z,rx,ry,k in(rows,)and():pass
 def R_(z,rx,ry,k,in_=0):
  def f(a):w=1+.050*k*sin((10 if d<2 else 4)*a)*(d<3);p=V(((rx-in_)*w*sin(a),-.012-(ry-in_)*w*cos(a),z+.012*k*sin(5*a)));b.bone=weights(b,p);return p
  return f
 L=[R_(*r) for r in rows];v=[1-i/(len(L)-1) for i in range(len(L))]
 grid(b,L[::-1],n,'skirt',uvv=v[::-1])
 if d<3:z,rx,ry,k=rows[-1];grid(b,[R_(z,rx,ry,k,0),R_(z+.02,rx,ry,k,.016),R_(rows[-2][0]+.06,rows[-2][1],rows[-2][2],k*.6,.03)][::-1],n,['skirt','trim'],uvv=[.5,.3,.1])
 b.bone={'pelvis':.4,'spine':.6}
 if d<3:b.loft([((0,-.012,z),X*(r+.004),Y*(q+.004)) for z,r,q in((.872,.312,.276),(.880,.328,.292),(.918,.320,.284),(.926,.290,.258))] if d<2 else [((0,-.012,z),X*r,Y*q) for z,r,q in((.872,.328,.292),(.926,.312,.276))],'trim',n_(26,d,8),cap=False)
def coat(b,d):
 n=(24,15,10,7)[d];rows=((1.285,.120,.128,-.070),(1.262,.170,.165,-.060),(1.215,.272,.206,-.045),(1.10,.326,.300,-.040),(.96,.330,.300,-.026),(.80,.380,.340,-.012),(.62,.440,.396,0),(.47,.484,.430,0),(.445,.484,.430,0));rows=rows if d==0 else rows[::2] if d==1 else (rows[0],rows[2],rows[5],rows[8]) if d==2 else (rows[1],rows[5],rows[8])
 def R_(z,rx,ry,y,in_=0):
  def f(a):k=smoothstep(.8,.45,z);w=1+.030*k*sin(8*a)*(d<2);p=V(((rx-in_)*w*sin(a),y-(ry-in_)*w*cos(a),z));b.bone=weights(b,p);return p
  return f
 z0,z1=rows[-1][0],rows[0][0];vv=lambda z:(z-z0)/(z1-z0);grid(b,[R_(*r) for r in rows[::-1]],n,'coatart',uvv=[vv(r[0]) for r in rows[::-1]])
 if d<3:z,rx,ry,y=rows[-1];grid(b,[R_(z+.10,rx-.02,ry-.02,y,.02),R_(z,rx,ry,y,0)],n,'coat',uvv=[.1,.4])
 if d<2:
  for z in(1.09,.965,.84,.715):p=interp([(-r[0],r[3]-r[2]) for r in rows],-z);b.bone=weights(b,V((0,0,z)));b.lathe([(0,.020),(.028,.018),(.034,.006),(.034,-.006)],'button',n_(12,d,6),aim((0,p-.008,z),(0,-1,.1)),cap=False)
  b.bone={'pelvis':1};[b.box((.150,.030,.105),'trim',.010 if d==0 else 0,T((s*.246,-.290,.735),(8,0,s*38)),1) for s in(-1,1)];[b.box((.140,.032,.075),'coat',.010 if d==0 else 0,T((s*.245,-.294,.728),(8,0,s*38)),1) for s in(-1,1)]
 if d<3:     # a collar that keeps the wind out
  b.bone='chest';b.loft([((0,-.066,1.225),X*.215,Y*.205),((0,-.066,1.240),X*.232,Y*.222),((0,-.074,1.305),X*.166,Y*.168),((0,-.074,1.308),X*.148,Y*.150)],'trim',n_(22,d,7),cap=False)
 for s,k in((-1,'R'),(1,'L')):
  S_,E_,H1=(ARM.data.bones['upperarm.'+k].head_local,ARM.data.bones['upperarm.'+k].tail_local,ARM.data.bones['forearm.'+k].tail_local);u,f='upperarm.'+k,'forearm.'+k
  P=[S_+V((-s*.045,-.004,.022)),S_.lerp(E_,.30),S_.lerp(E_,.80),E_+(E_-S_.lerp(H1,.5)).normalized()*.018,E_.lerp(H1,.25),E_.lerp(H1,.62)];W_=['clavicle.'+k,u,u,{u:.5,f:.5},f,f];r=[.092,.112,.104,.104,.106,.124];ix=(0,1,2,3,4,5) if d<2 else (0,2,3,5);b.tube([P[i] for i in ix],[r[i]*(1,1,1.05,1.15)[d] for i in ix],'sleeve',(14,9,6,4)[d],ws=[W_[i] for i in ix],up=Y,uv=lambda q,w:(q,1-w),cap=d>1)
  if d<2:b.bone=f;e=(H1-E_).normalized();c=E_.lerp(H1,.62);b.tube([c-e*.035,c-e*.030,c+e*.012,c+e*.012,c-e*.03],[.118,.134,.134,.108,.090],'trim',n_(14,d,7),cap=False,up=Y)
# ---------------------------------------------------------------- the bag. Hangs on the bone board
BAG=T((.880,-.215,.330),(0,5,-52))      # the middle of its bottom, label turned to the front and to her left
BH,BU,BV=.67,.215,.445              # height, half depth, half width
def bag(b,d,where):
 b.bone='board';b.on(BAG);n=(28,18,10,6)[d]
 def R_(t,o=0):
  z=BH*t;g=.86+.20*t-.05*sin(pi*t)*-1.0;ku,kv=(BU*g+.035*sin(pi*min(1,t*1.1)))+o,(BV*(.88+.15*t))+o
  def f(a):
   # rounded box; the rim sags between the handles
   c,s=cos(a),sin(a);e=.62;p=V((copysign(abs(s)**e,s)*ku,-copysign(abs(c)**e,c)*kv,z));p.z-=.045*t**6*(1-abs(c)**1.5)*(d<3);return p
  return f
 ts=(0,.06,.30,.55,.80,1) if d<2 else (0,.5,1) if d==2 else (0,1)
 L=[R_(t) for t in ts];uv_=[.005+.99*t for t in ts]
 grid(b,L,n,'bagA',uvv=uv_)
 G=grid(b,[R_(1),R_(1,-.022),R_(.80,-.034)] if d<3 else [R_(1),R_(.75,-.04)],n,'bagin',uvv=[.9,.6,.1] if d<3 else [.9,.1])
 with b.at((0,0,BH*.80)):b.loft([((0,0,0),X*(BU*1.02),Y*(BV*.96)),((0,0,.02),X*0,Y*0)],'bagin',n_(16,d,4),cap=False,k=.7)
 b.loft([((0,0,0),X*BU*.86,Y*BV*.88),((0,0,-.012),X*0,Y*0)],'bagin',n_(16,d,4),cap=False,k=.62)
 if d<3:
  # two thick rope handles. The inner one is in her hand, the other one hangs over the label
  Mi=BAG.inverted();h=Mi@V((.420,-.302,1.004));z=BH-.055;i=-BU*1.02;r=.021 if d<2 else .028
  if d<2:b.tube([(i-.012,-.235,z-.10),(i-.030,-.235,z),(i*.5+h.x*.5-.02,-.20,(BH+h.z)/2),h+V((0,-.055,0)),h+V((0,.055,0)),(i*.5+h.x*.5-.02,.17,(BH+h.z)/2),(i-.030,.215,z),(i-.012,.215,z-.10)],r,'rope',n_(6,d,4),sm=2 if d==0 else 0,up=X)
  o=BU*1.06+.018
  b.tube([(o,-.235,z-.12),(o+.012,-.235,z),(o+.040,-.195,BH+.030),(o+.075,-.08,BH+.035),(o+.085,.06,BH+.028),(o+.045,.185,BH+.020),(o+.012,.225,z),(o,.225,z-.12)][::(1,1,2)[d]],r,'rope',n_(6,d,4),sm=2 if d==0 else 0,up=X)
  if d==0:[b.ball((x,y,z-.10),(.018,.036,.036),'gold',8,5) for x in(i-.010,o) for y in(-.235,.22)]
 b.M=b.stack.pop()
def wing(b,d,M,r=1):
 # one water wing: two fat chambers. The same as on the tough surfers
 if d==2:b.lathe([(.08*r,-.07),(.172*r,.0),(.172*r,.085),(.08*r,.15)],'neon',6,M)
 elif d<2:b.lathe([(.082*r,-.075),(.135*r,-.070),(.172*r,-.030),(.166*r,.022),(.140*r,.045),(.166*r,.068),(.170*r,.118),(.132*r,.155),(.082*r,.158),(.076*r,.04),(.082*r,-.075)],['neon','neon','neon','neondk','neondk','neon','neon','neon','neondk','neondk'],n_(14,d,7),M,cap=False)
 else:b.lathe([(.05*r,-.08),(.180*r,.0),(.175*r,.10),(.05*r,.16)],'neon',6,M)
 if d==0:b.lathe([(.018,0),(.016,.03),(.022,.034),(.0,.045)],'navy',8,M@T((.160*r,0,-.005),(0,80,0)))
def cushion(b,d,M,k=1):
 # the dam's water wing: a sofa cushion with piping
 b.on(M@T(s=k));n=(16,10,8,4)[d];S=lambda e,z:((0,0,z),X*.205*e,Y*.170*e)
 b.loft([((0,0,-.085),X*0,Y*0),S(.55,-.080),S(.88,-.052),S(1,0),S(.88,.052),S(.55,.080),((0,0,.085),X*0,Y*0)] if d<2 else [S(.6,-.07),S(1,0),S(.6,.07)],'neon',n,k=.55)
 if d<2:b.tube([(.209*copysign(abs(sin(a))**.55,sin(a)),-.174*copysign(abs(cos(a))**.55,cos(a)),0) for a in(tau*i/n for i in range(n))],.012,'navy',5,closed=True,up=Z);b.ball((0,0,.080),(.022,.022,.012),'navy',7,4)
 b.M=b.stack.pop()
def pot(b,d,M,r=.36,h=.34,where='coast'):
 # upside down, as people wear it: the origin is the middle of the rim. A cooking pot, and a dustbin at the dam
 b.on(M);n=n_(22,d,7)
 if where=='dam':
  h*=1.12;prof=[(r*.985,.012),(r*1.04,.0),(r*1.045,.030),(r*1.0,.036)]
  if d<2:
   for q in(.30,.38,.46,.62,.70):prof.append((r*(1.0-.13*q)+(.012 if round(q*100)%16==14 else 0),h*q))
  prof+=[(r*.86,h*.95),(r*.89,h*.975),(r*.85,h),(0,h*.985)];prof=prof if d<2 else [(r*1.04,0),(r*.86,h),(0,h)];b.lathe(prof,'steel',n,cap=False)
 else:b.lathe([(r*.965,.010),(r*1.045,.0),(r*1.055,.022),(r*1.0,.030),(r*.995,h*.55),(r*.93,h*.88),(r*.70,h),(0,h*1.015)] if d<2 else [(r*1.05,.0),(r*.98,h*.8),(0,h)] if d==3 else [(r*1.05,0),(r*1.0,h*.6),(r*.75,h),(0,h)],'steel',n,cap=False)
 if d<3:b.lathe([(r*.965,.010),(r*.95,h*.5),(r*.6,h*.86),(0,h*.9)][::-1],'dark',n_(16,d,7),cap=False);flip_last(b)
 for s in(-1,1):
  if d<3:b.tube([(s*r*.96,-.085,h*.42),(s*(r+.085),-.075,h*.42),(s*(r+.095),.075,h*.42),(s*r*.96,.085,h*.42)],.021,'black',n_(8,d,4),sm=2-min(d,2),ends=d==0)
  else:b.box((.10,.17,.05),'black',0,T((s*(r+.04),0,h*.42)),1)
 b.M=b.stack.pop()
LAST=0
def flip_last(b):
 # turn the last lathe inside out, so that you can look into it
 n=0
 for k in range(len(b.f)-1,-1,-1):
  if b.uv[k][0]!='dark':break
  b.f[k].reverse();b.uv[k][1]=b.uv[k][1][::-1] if b.uv[k][1] else None
def bottle(b,d,M):
 # sun cream for the whole beach
 b.on(M)
 if d==3:b.lathe([(.11,0),(.11,.40),(.05,.52)],'lotion',4);b.M=b.stack.pop();return
 n=n_(14,d,6);b.lathe([(0,-.02),(.098,-.02),(.112,.0),(.112,.06)],'lotion',n,cap=False);label(b,.113,.06,.34,n+n%2);b.lathe([(.112,.34),(.110,.38),(.085,.42),(.045,.435)],'lotion',n,cap=False);b.lathe([(.056,.430),(.056,.520),(.048,.530),(0,.530)],'cap',n_(14,d,5),cap=False)
 b.M=b.stack.pop()
def label(b,r,z0,z1,n):
 # the picture twice around, so it can be read from both sides
 v0,f0=len(b.v),len(b.f);h=n//2;G=[[b.vt((r*sin(tau*j/n),-r*cos(tau*j/n),z)) for j in range(n)] for z in(z0,z1)]
 for j in range(n):u=(j%h)/h;b.fc([G[0][j],G[0][(j+1)%n],G[1][(j+1)%n],G[1][j]],'label',[(u,0),(u+1/h,0),(u+1/h,1),(u,1)])
def thermos(b,d,M):
 b.on(M)
 if d==3:b.lathe([(.09,0),(.09,.42)],'tartan',4);b.lathe([(.07,.42),(.06,.57)],'red',4);b.M=b.stack.pop();return
 n=n_(16,d,6);b.lathe([(0,-.02),(.085,-.02),(.092,-.005),(.092,.03)],'steel',n,cap=False);b.lathe([(.092,.03),(.092,.40)],'tartan',n,cap=False,uv=lambda u,v:(min(1,u),v));b.lathe([(.092,.40),(.090,.42),(.066,.45)],'steel',n,cap=False);b.lathe([(.074,.445),(.078,.455),(.070,.565),(.060,.575),(0,.575)],'red',n,cap=False)
 if d<2:b.tube([(.070,0,.555),(.120,0,.550),(.125,0,.480),(.074,0,.470)],.010,'red',n_(6,d,4),sm=1 if d==0 else 0)
 b.M=b.stack.pop()
def draped(b,d,P,w,sw='towelart',th=.012,up=Y):
 # a towel along a path, w wide
 b.tube(P,[(w,th)]*len(P),sw,n_(8,d,4),up=up,sm=(2,1,0,0)[d],k=.6,uv=lambda u,v:(min(1,abs(1-2*u)),v))
def stuff(d,where):
 # what sticks out of the bag. Gone when she has thrown everything at people
 b=B();b.bone='board';b.on(BAG);dam=where=='dam'
 if dam:cushion(b,d,T((.02,-.235,BH+.105),(4,78,18)),1.0);cushion(b,d,T((-.075,-.10,BH+.085),(0,96,30)),.92) if d<1 else 0
 else:
  wing(b,d,T((.030,-.270,BH+.075),(72,10,58)));wing(b,d,T((-.045,-.085,BH+.070),(84,-14,30))) if d<2 and where=='coast' else 0
 pot(b,d,T((.00,.175,BH+.215),(158,8,20)) if not dam else T((.0,.185,BH+.24),(164,8,20)),.235,.27,where)
 M=T((.075,-.005,BH-.10),(9,14,0))
 if where=='desert':bottle(b,d,T((.060,-.030,BH-.12),(-6,13,-48)))
 if dam:thermos(b,d,T((.070,-.015,BH-.12),(-5,13,0)))
 # a towel hangs over the back end
 o=BV*1.03;draped(b,d,[(-.02,.14,BH-.06),(-.02,.30,BH+.030),(-.01,o-.01,BH+.042),(0,o+.055,BH-.05),(0,o+.050,BH-.22),(0,o+.030,BH-.36)],.125,up=X)
 b.M=b.stack.pop();return b.make('mum-stuff_LOD%d'%d,None,rig=ARM,sharp=50)
HOLD_=V((-.492,-.455,1.250))       # the fist
def holds(kind,d,where):
 b=B();b.bone='hand.R'
 if kind=='pot':b.on(Matrix.Translation(HOLD_+V((-.030,-.290,.035))));pot(b,d,T((0,0,0),(0,0,84)),.300,.30,where);b.M=b.stack.pop()
 elif where=='dam':cushion(b,d,T(HOLD_+V((0,-.06,.150)),(82,0,10)),1.05);cushion(b,d,T(HOLD_+V((.02,-.215,.140)),(74,0,-6)),1.0) if d<3 else 0
 else:
  for k,(o,r) in enumerate((((-.02,-.05,.130),(4,8,0)),((.015,-.075,.395),(-10,-12,40)))):wing(b,d,T(HOLD_+V(o),r),1.0)
 return b.make('mum-holds-%s_LOD%d'%(kind,d),None,rig=ARM,sharp=50)
def wears(d,where):
 # the bag's revenge: everything at once, on herself
 b=B()
 for s,n in((-1,'R'),(1,'L')):
  S_,E_=ARM.data.bones['upperarm.'+n].head_local,ARM.data.bones['upperarm.'+n].tail_local;b.bone='upperarm.'+n;v=(E_-S_).normalized();M=aim(S_.lerp(E_,.42),v,Y)
  if where=='dam':cushion(b,d,aim(S_.lerp(E_,.42)+V((s*.105,0,.03)),V((s,0,.35)),v),1.05)
  else:wing(b,d,M,1.16)
 b.bone='head';pot(b,d,HAT@T((.07,.03,.165),(14,-20,20)),.375,.34,where)
 b.bone='chest';P=[(.215,-.285,.905),(.200,-.292,1.06),(.175,-.215,1.215),(.105,.005,1.295),(0,.075,1.300),(-.105,.005,1.295),(-.175,-.215,1.215),(-.205,-.300,1.06),(-.225,-.300,.86)];W_=['spine','chest','chest','chest','chest','chest','chest','chest','spine']
 q=catmull([V(p) for p in P],(2,1,1,1)[d]);k=(2,1,1,1)[d];b.tube(q,[(.070,.014)]*len(q),'towelart',n_(10,d,4),up=X,k=.6,ws=[W_[min(8,i//k)] for i in range(len(q))],uv=lambda u,v:(min(1,abs(1-2*u)),v)) if d<3 else 0
 return b.make('mum-wears_LOD%d'%d,None,rig=ARM,sharp=50)
# ---------------------------------------------------------------- her
def mum(d,where):
 b=B();hat(b,d,where);head(b,d,where);feet(b,d,where);bag(b,d,where)
 coat(b,d) if where=='dam' else skirt(b,d,where)
 g=b.make('g',None,rig=ARM,sharp=66);return one('surfer-mum_LOD%d'%d,[body(d,where),g])
# ---------------------------------------------------------------- the gear for everybody else: any body of the crowd, any hat
def gear(kind,d,where):
 b=B()
 if kind=='wings':
  for s,n in((-1,'R'),(1,'L')):
   S_,E_=ARM.data.bones['upperarm.'+n].head_local,ARM.data.bones['upperarm.'+n].tail_local;b.bone='upperarm.'+n;v=(E_-S_).normalized()
   if where=='dam':cushion(b,d,aim(S_.lerp(E_,.42)+V((s*.085,0,.03)),V((s,0,.35)),v),1.0)
   else:wing(b,d,aim(S_.lerp(E_,.30),v,Y))
 else:
  b.bone='head';M=T((0,-.030,1.800),(-7,4,0));pot(b,d,M,.400,.36,where)
  if d<2:       # tied on with a big bow. Mothers think of that
   for s in(-1,1):b.tube([M@V((s*.392,-.03,.02)),(s*.372,-.100,1.62),(s*.320,-.165,1.40),(s*.200,-.275,1.235),(s*.030,-.330,1.190)],[(.007,.021)]*5,'neon',5,sm=2 if d==0 else 1,up=Y)
   c=V((0,-.345,1.186));[b.ball(c+V((s*.064,0,.008)),(.060,.021,.036),'neon',n_(9,d,5),n_(5,d,3),rot=(0,s*-18,0)) for s in(-1,1)];b.ball(c,(.022,.024,.024),'neondk',n_(8,d,5),n_(5,d,3))
 return b.make('gear-%s_LOD%d'%(kind,d),None,rig=ARM,sharp=50)
