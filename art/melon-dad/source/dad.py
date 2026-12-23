# The melon dad on the crowd's own body: 21 bones, one picture, four distances. d is the distance, 0 near to 3 far. WHERE is Coast, Desert or Dam.
WHERE='Coast'
FROM=dict(finn=(2048,1024))
def fat(p,a,b,k):
 # push a point away from the line a-b
 v=(b-a);t=max(0,min(1,(p-a).dot(v)/v.length_squared));c=a+v*t;return c+(p-c)*k
_loft=B.loft
def loft_(s,rows,*a,**k):
 # a tube of only two rings gets its far lid the wrong way round in the kit
 f0=len(s.f);G=_loft(s,rows,*a,**k)
 if len(rows)==2 and len(G[0])>2 and len(G[1])>2 and len(s.f)-f0==len(G[0])+2:
  s.f[-1].reverse()
  if s.uv[-1][1]:s.uv[-1][1]=s.uv[-1][1][::-1]
 return G
B.loft=loft_
def quad(b,ids,reg,uv,out):
 # one face that looks towards out
 p=[b.v[i] for i in ids];n=V((0,0,0))
 for i in range(1,len(p)-1):n+=(p[i]-p[0]).cross(p[i+1]-p[0])
 if n.dot(b.M.to_3x3()@V(out))<0:ids,uv=ids[::-1],uv[::-1]
 b.fc(ids,reg,uv)
def turned_(b,P,reg,n,M,uv):
 # a ring from an open outline (radius, height). Its outside is on the left of the outline, also for undersides
 b.on(M);g=[[b.vt((r_*sin(tau*j/n),-r_*cos(tau*j/n),z)) for j in range(n)] if r_ else [b.vt((0,0,z))]*n for r_,z in P];N=len(P)-1
 for i in range(N):
  for j in range(n):
   k=(j+1)%n;I=[g[i][j],g[i][k],g[i+1][k],g[i+1][j]];U=[uv(j/n,i/N),uv((j+1)/n,i/N),uv((j+1)/n,(i+1)/N),uv(j/n,(i+1)/N)];z=[x for x in range(4) if I[x] not in I[:x]];a=tau*(j+.5)/n;dr,dz=P[i+1][0]-P[i][0],P[i+1][1]-P[i][1];quad(b,[I[x] for x in z],reg,[U[x] for x in z],(-dz*sin(a),dz*cos(a),dr))
 b.M=b.stack.pop()
# ---------------------------------------------------------------- his own skin: Finn's body without torso, feet, left hand, hair and board
GONE=('hair','root','band','metal','flower','brow','trim','trim2','strap','sole','torso','hat','deck','rail','fin')
def skin_(d):
 src=bpy.data.objects['surfer-finn_LOD%d'%d];me=src.data.copy();ob=bpy.data.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 names=[g.name for g in ob.vertex_groups];TX,TY=FROM['finn'];bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=[];nose=set();Bn=ARM.data.bones
 for f in bm.faces:
  L=[((l[uv].uv.x*4096-TX),((1-l[uv].uv.y)*4096-TY)) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(b for _,b in L)/len(L);key=next((k for k,(x,y,w,h) in {**KEYS,'face':(0,0,1024,512),'torso':(0,512,512,256),'bottom':(512,512,512,256),'arm':(0,768,256,256),'skin':(256,768,256,256),'eye':(768,768,256,256)}.items() if x<=cx<x+w and y<=cy<y+h),'')
  W={}
  for v in f.verts:
   for k,w in v[dl].items():W[names[k]]=W.get(names[k],0)+w
  top=max(W,key=W.get);c=f.calc_center_median()
  if key in GONE or top=='board' or top.startswith(('foot','hand')) or (top.startswith('calf') and c.z<(.16 if d<2 else .10)):out.append(f);continue
  if key=='blush' and abs(c.x)>.2:key='skin'     # inside of the ears
  if key=='blush':nose|=set(f.verts)
  reg={'bottom':'shorts','blush':'nose'}.get(key,key);x0,y0,w0,h0=(0,0,1024,512) if key=='face' else {'bottom':(512,512,512,256),'arm':(0,768,256,256),'skin':(256,768,256,256),'eye':(768,768,256,256)}.get(key,KEYS.get(key));X0,Y0,W0,H0=REG[reg]
  for l,(a,q) in zip(f.loops,L):
   s,t=max(.03,min(.97,(a-x0)/w0)),max(.03,min(.97,(q-y0)/h0))
   if key=='skin' and top=='head' and False:pass
   l[uv].uv=((X0+s*W0)/2048,1-(Y0+t*H0)/2048)
 bmesh.ops.delete(bm,geom=out,context='FACES')
 if d>1:      # close the ends of the arms, the hands are other pieces
  for f in bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary and all(max(v[dl].items(),key=lambda x:x[1])[0] in(names.index('forearm.R'),names.index('forearm.L'),names.index('hand.R'),names.index('hand.L')) for v in e.verts)],sides=12)['faces']:
   for l in f.loops:X0,Y0,W0,H0=REG['skin'];l[uv].uv=((X0+W0/2)/2048,1-(Y0+H0/2)/2048)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');nose={v for v in nose if v.is_valid}
 for v in bm.verts:
  W={names[k]:w for k,w in v[dl].items()};top=max(W,key=W.get);p=v.co.copy()
  if v in nose:v.co=V((0,-.355,1.462))+(p-V((0,-.345,1.462)))*(1.42 if d<3 else 1.6);continue
  s=top[-1]
  if top[:-2] in('upperarm','forearm'):
   q=Bn[top];p=fat(p,q.head_local,q.tail_local,1.20)
  elif top[:-2]=='calf' or (top[:-2]=='thigh' and p.z<.42):p=fat(p,Bn['thigh.'+s].tail_local,Bn['calf.'+s].tail_local,1.04+.16*smoothstep(.27,.42,p.z))
  elif top[:-2]=='thigh' or top=='pelvis':     # wide shorts
   k=smoothstep(.45,.76,p.z);p=V((p.x*(1.20+.24*k)+(.012 if p.x>0 else -.012)*(1-k),-.012+(p.y+.012)*(1.18+.30*k),p.z-.035*smoothstep(.66,.82,p.z)*(1-smoothstep(-.12,.10,p.y))))
  elif top=='head' and v.co.z<1.50 and p.y<.12:     # cheeks and jaw of somebody who finishes the children's plates too
   k=smoothstep(1.50,1.34,p.z) if False else 1-smoothstep(1.33,1.50,p.z);p=V((p.x*(1+.13*k),p.y*(1+.035*k),p.z-.012*k))
  elif top in('neck','chest'):p=V((p.x*1.20,(p.y+.07)*1.18-.07,p.z))
  v.co=p
 bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM;return ob
# ---------------------------------------------------------------- belly, and what is stretched over it
BELLY=[(.700,.215,-.185,.135),(.735,.275,-.275,.160),(.775,.322,-.372,.178),(.840,.352,-.440,.182),(.915,.360,-.468,.182),(.990,.346,-.445,.178),(1.065,.314,-.372,.170),(1.135,.272,-.270,.158),(1.200,.225,-.205,.135),(1.250,.165,-.175,.090),(1.290,.110,-.150,.045)]
def girth(z):
 # half width, front and back of his body at this height
 return tuple(interp([(r[0],r[k]) for r in BELLY],z) for k in(1,2,3))
def blend(z,y=0):
 # which bones carry the trunk at this height
 a=smoothstep(.74,.90,z);b=smoothstep(.93,1.10,z);return {'pelvis':1-a,'spine':a*(1-b),'chest':a*b}
def belly(b,d):
 rows=[r for i,r in enumerate(BELLY) if d<2 or i in((1,3,4,6,8,10) if d==2 else (1,4,10))];n=(28,13,9,6)[d];R_=[];ws=[]
 for z,x,f,k in rows:R_.append(((0,(f+k)/2,z),X*x,Y*(k-f)/2));ws.append(blend(z))
 L=[0]
 for p,q in zip(rows,rows[1:]):L.append(L[-1]+hypot(q[0]-p[0],q[2]-p[2]))
 v=[max(0,(a/L[-1]-.10)/.90) for a in L];N=len(rows)-1;b.loft(R_,'belly',n,False,ws=ws,uv=lambda s,t:(s,v[round(t*N)]),phase=n/2)
def shell(b,rows,n,out,inn,thick=.018,uvs=None,fringe=0):
 # cloth around him, open at the front. rows: height, half width, front, back, opening on each side in degrees, weights. Two layers, because the game only draws front faces
 G=[];H=[];m=len(rows);L=[0]
 for i,(z,x,f,k,o,w) in enumerate(rows):
  g=[];h=[];c=(f+k)/2;q=(k-f)/2
  for j in range(n+1):
   t=j/n;a=radians(o)+(tau-2*radians(o))*t;e=min(t,1-t)*n/ max(1,n)*8;s,co=sin(a),-cos(a);y=z-(fringe if i==0 and j%2 else 0);g.append(b.vt((s*x,c+co*q,y),w));h.append(b.vt((s*(x-thick),c+co*(q-thick),y+.002),w))
  G.append(g);H.append(h)
 uvs=uvs or (lambda t,i:(1-abs(2*t-1),i/(m-1)))
 for i in range(m-1):
  c=V((0,(rows[i][2]+rows[i][3])/2,0))
  for j in range(n):
   T_=[(j/n,i),((j+1)/n,i),((j+1)/n,i+1),(j/n,i+1)];p=(b.v[G[i][j]]+b.v[G[i+1][j+1]])/2;o=b.M.inverted()@p-c;o=V((o.x,o.y,(rows[i][1]-rows[i+1][1])/max(.01,abs(rows[i+1][0]-rows[i][0]))*o.length*.5));quad(b,[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],out,[uvs(*q) for q in T_],o);quad(b,[H[i][j+1],H[i+1][j+1],H[i+1][j],H[i][j]],inn,[(q[0],q[1]/(m-1)) for q in T_[1:]+T_[:1]],-o)      # split along the same diagonal, or the inside shows through
 for e in(0,-1):      # both front edges
  for i in range(m-1):quad(b,[G[i][e],H[i][e],H[i+1][e],G[i+1][e]],out,[(0,i/(m-1)),(.012,i/(m-1)),(.012,(i+1)/(m-1)),(0,(i+1)/(m-1))],(1 if e else -1,-.4,0))
 for i,s in((0,-1),(m-1,1)):
  for j in range(n):quad(b,[G[i][j],G[i][j+1],H[i][j+1],H[i][j]],out,[uvs(j/n,i),uvs((j+1)/n,i),uvs((j+1)/n,i),uvs(j/n,i)],(0,0,s))
 return G
def sleeves(b,d,sw='shirt',long_=.60,wide=.150):
 for s,n in((-1,'R'),(1,'L')):
  q=ARM.data.bones['upperarm.'+n];A,B_=q.head_local,q.tail_local;v=(B_-A).normalized();l=(B_-A).length;M=aim(A,v,-Y);u0=.05 if s<0 else .55;C={'chest':.35,'clavicle.'+n:.45,'upperarm.'+n:.20};U={'upperarm.'+n:1}
  P=[(-.085,.055,C),(-.055,.110,C),(.0,.132,{'clavicle.'+n:.4,'upperarm.'+n:.6}),(l*.30,.136,U),(l*long_*.97,wide,U),(l*long_,wide*.97,U),(l*long_*.92,wide*.86,U),(l*.28,.10,U)] if d<2 else [(-.06,.09,C),(l*.1,.136,U),(l*long_,wide,U),(l*long_*.9,.09,U)] if d==2 else [(-.05,.10,C),(l*long_,wide,U)]
  N=len(P)-1;z_=[p[0] for p in P];b.on(M);b.loft([((0,0,p[0]),X*p[1],Y*p[1]) for p in P],[sw]*(N-2)+['back']*2 if d<3 else sw,(14,7,5,4)[d],d==3,ws=[p[2] for p in P],uv=lambda a,t:(u0+.40*a,max(.02,min(.98,.95-.62*(z_[round(t*N)]+.085)/(l*long_+.085)))));b.M=b.stack.pop()
def hem(z):return 0
def shirt(b,d):
 # wide open, because it hasn't closed since 2009. In the desert it is a beach towel worn as a poncho, in autumn grandma's knitted vest over the shirt
 towel=WHERE=='Desert';cloth='shirt' if WHERE=='Coast' else 'extra';wider=1.5 if towel else 1;uvs=(lambda m:None) if WHERE=='Coast' else (lambda m:lambda t,i:(.04+.92*(1-abs(2*t-1)),.97-.94*i/(m-1)))
 n=(20,11,7,5)[d];R_=[]
 for z,fl,o,w in ((.790,.075,56,1),(.860,.055,55,1),(.960,.036,50,1),(1.060,.030,43,1),(1.150,.030,36,1),(1.225,.030,33,1),(1.272,.022,34,1)):
  if d==1 and z==.860 or d>1 and z in(.860,.960,1.150) or d==3 and z in(1.060,1.225):continue
  x,f,k=girth(max(z,.835));R_.append((z-(.045 if towel and z<.80 else 0),x+fl*wider,f-fl*wider,k+fl*(1.15 if towel else 1),o*(.86 if towel else 1),blend(z)))
 shell(b,R_,n,cloth,'back',.018 if d<2 else .012,uvs(len(R_)),.050 if towel else 0);sleeves(b,d,'extra' if towel else 'shirt',.80 if towel else .60,.185 if towel else .150)
 if d<2:      # a collar the size of two slices of pizza
  C={'chest':1};shell(b,[(1.215,.262,-.262,.170,24,C),(1.262,.205,-.225,.140,24,C),(1.300,.142,-.176,.095,26,C)],(18,8)[d],'extra' if towel else 'shirt','extra' if towel else 'shirt',.014,(lambda t,i:(1-abs(2*t-1),.30+.13*i)) if towel else (lambda t,i:(.18+.6*(1-abs(2*t-1)),.62+.16*i)))
# ---------------------------------------------------------------- hands, socks and sandals
def hframe(n):
 # at the wrist: x towards his middle, y out of the palm, z along the fingers
 q=ARM.data.bones['hand.'+n];u=(q.tail_local-q.head_local).normalized();p=-Y;p=(p-u*p.dot(u)).normalized();x=p.cross(u);s=1 if n=='R' else -1
 if x.x*s<0:x=-x
 return frame_(x,p,u,q.head_local)
def frame_(x,y,z,p):return Matrix.Translation(V(p))@Matrix((V(x),V(y),V(z))).transposed().to_4x4()
def hand(b,n,d,curl,thumb):
 # palm, four fingers and a thumb. curl per finger from the thumb's side: 0 straight, 1 a fist
 b.bone='hand.'+n;b.on(hframe(n));sw='skin';M=b.M.to_3x3().determinant()<0
 if d==3:b.box((.15,.10,.19),sw,0,T((0,.02,.08)),1);b.M=b.stack.pop();return
 b.tube([(0,0,-.035 if d<2 else -.10),(0,.004,.02),(0,.006,.075),(0,.006,.125)],[(.062,.058) if d<2 else (.084,.078),(.080,.056),(.092,.052),(.080,.040)],sw,(12,7,5)[d],up=Y,ends=d==0)
 for i,c in enumerate(curl):
  if d==2 and i in(1,3):continue
  x=.068-.045*i if d<2 else .045-.045*i;l=(.135,.142,.132,.112)[i]*(1.12 if c<0 else 1);r=(.0285,.029,.028,.026)[i]*(1 if d<2 else 1.5);c=max(0,c);o=V((x*1.02,.012,.112));p=[o];a=0
  for q,(k,w) in enumerate(((.42,1.35),(.32,1.75),(.26,1.2))):a+=c*w;o=o+V((x*.18*(1-c)*k,sin(a)*l*k,cos(a)*l*k));p.append(o)
  if d==2:p=[p[0],p[3]] if c<.4 else [p[0],p[1],p[3]]
  if d==1:p=[p[0],p[1],p[3]]
  b.tube(p,[r*.96]+[r]*(len(p)-2)+[r*.90],sw,(8,5,3)[d],ends=d==0,up=X)
 if thumb=='out':P=[(.066,.012,.020),(.112,.030,.062),(.142,.040,.118)]
 else:P=[(.062,.030,.025),(.082,.072,.070),(.030,.098,.098)]
 b.tube(P if d<2 else [P[0],P[2]],[.036,.033,.028] if d<2 else [.04,.036],sw,(8,5,3)[d],ends=d==0,up=X);b.M=b.stack.pop()
def feet(b,d):
 for s,n in((-1,'R'),(1,'L')):
  F=V((s*.205,-.978,0)).normalized();S_=V((-F.y,F.x,0));M=frame_(S_,F,Z,(s*.212,-.045,0));b.on(M);b.bone='foot.'+n;m=(12,8,5,4)[d]
  if d>1:b.box((.19,.42,.11),'sandal',0,T((0,.01,.055)),1);d<3 and b.box((.15,.12,.12),'sock',0,T((0,.165,.075)),1);b.M=b.stack.pop();b.bone='calf.'+n;b.box((.200,.200,.24),'sock',0,T((s*.190,-.005,.225)),1);continue
  # sole, sock, straps
  O=[(.095*sin(t)*(1+.12*cos(t)),.215*cos(t)) for t in(tau*i/m for i in range(m))];b.prism(O,.050,'sole','sandal',.010 if d==0 else 0,T((0,.012,.026)))
  b.tube([(0,-.145,.105),(0,-.06,.112),(0,.06,.108),(0,.145,.095),(0,.190,.088)],[(.056,.054),(.066,.066),(.078,.060),(.080,.046),(.056,.034)] ,'sock',(12,7,4)[d],up=Z,ends=d==0)
  for y,w,h in(((.108,.052,.142),(.008,.036,.186)) if d<2 else ((.08,.075,.165),)):
   P=[((.105 if y<.05 else .098)*sin(t)*(1-.17*abs(sin(t))**9),y,.032+(h-.032)*max(0,cos(t))**.62) for t in(radians(-90+180*i/(10,3,2)[d]) for i in range((11,4,3)[d]))];strap(b,P,w,.013,'sandal',d)
  if d==0:b.box((.030,.030,.014),'buckle',.004,T((.070 if s>0 else -.070,.010,.172),(0,38*(1 if s>0 else -1),0)),1)
  b.M=b.stack.pop();b.bone='calf.'+n;c=V((s*.188,-.004,0));b.tube([V((s*.203,.022,.10)),V((s*.191,.000,.19)),V((s*.178,-.027,.285))],[.076,.082,.090],'sock',(12,7,4)[d],cap=False)
  P=[(.070,.258),(.101,.268),(.104,.296),(.101,.322),(.050,.330)] if d<2 else [(.10,.26),(.10,.34)];b.lathe(P,['sock','sockband' ,'sock','sock'] if d==0 else ['sock','sockband','sock','sock'][:len(P)-1] if d<2 else 'sock',(14,7,4)[d],Matrix.Translation(V((s*.177,-.030,0))),cap=d>1)
def strap(b,P,w,h,sw,d):
 # a flat band along a path that lies across Y
 P=[V(p) for p in P];g=[];c=sum(P,V((0,0,0)))/len(P)
 for i,p in enumerate(P):
  t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();n=V((t.z,0,-t.x));n=n if n.dot(p-c)>0 else -n;g.append([b.vt(p+n*h+Y*w),b.vt(p+n*h-Y*w),b.vt(p-Y*w),b.vt(p+Y*w)]);g[-1].append(n)
 for k,(a,q) in enumerate(zip(g,g[1:])):
  o=a[4]+q[4]
  for x,y,f in((0,1,o),(1,2,-Y),(3,0,Y),(2,3,-o))[:4 if d<2 else 3]:quad(b,[a[x],a[y],q[y],q[x]],sw,[(.2,.35+.3*k/len(g)),(.8,.35+.3*k/len(g)),(.8,.35+.3*(k+1)/len(g)),(.2,.35+.3*(k+1)/len(g))],f)
# ---------------------------------------------------------------- head: mustache, brows, short hair, hat with sunglasses
def face(b,d):
 b.bone='head'
 if d==3:b.box((.25,.07,.07),'hair',0,T((0,-.365,1.395)),1);return
 for s in(-1,1):
  P=[hp(s*x,y,v) for x,y,v in((.02,-1.045,.335),(.20,-1.075,.325),(.42,-.985,.275),(.60,-.865,.235),(.70,-.775,.285))];b.tube(P,[(.030,.030),(.052,.044),(.050,.040),(.032,.026),(.006,.006)],'hair',(9,6,4)[d],up=Z,sm=(2,1,0)[d])
  if d<2:b.tube([hp(s*x,y,v) for x,y,v in((.085,-1.02,.775),(.26,-1.055,.815),(.48,-.985,.805),(.74,-.80,.715))],[(.026,.020),(.040,.030),(.040,.028),(.010,.010)],'brow',(9,6)[d],up=Z,sm=2-d)
  else:b.box((.13,.05,.045),'brow',0,T(hp(s*.36,-1.0,.78),(0,0,s*18)),1)
  # sideburns, and hair that starts at the ears
  if d<2:b.tube([hp(s*1.02,-.20,.80),hp(s*1.055,-.24,.58),hp(s*1.02,-.32,.42)],[(.045,.020),(.050,.022),(.012,.008)],'hair',(7,5)[d],up=X,sm=1)
  k=(11,6,4)[d]      # the back of the head
 for i in range(k):
  t=radians(-104+208*(i+.5)/k);u,w=sin(t),cos(t)
  if d<2:b.tube([hp(u*1.02,.14+w*.88,.74),hp(u*1.10,.14+w*1.02,.60),hp(u*1.02,.14+w*.93,.36),hp(u*.95,.14+w*.84,.28)],[(.060,.030),(.074,.042),(.066,.036),(.030,.016)],'hair',(6,4)[d],up=V((w,-u,0)),sm=1 if d==0 else 0)
 if d==2:b.loft([(hp(0,.20,.32),X*.27,Y*.24),(hp(0,.18,.60),X*.31,Y*.27),(hp(0,.12,.80),X*.30,Y*.26)],'hair',7,False)
def shades(b,d,M):
 # mirrored sunglasses, pushed up
 b.on(M)
 if d<2:
  for s in(-1,1):
   O=[(s*(.090+.078*copysign(abs(sin(t))**.75,sin(t))),.062*copysign(abs(cos(t))**.8,cos(t))-.014*sin(t)*0) for t in(tau*i/(16,8)[d] for i in range((16,8)[d]))];b.prism([(x+s*.0,y) for x,y in [((p[0]-s*.09)*1.16+s*.09,p[1]*1.18) for p in O]],.022,'frame',None,.005 if d==0 else 0);b.prism(O,.012,'lens','frame',0,T((0,0,.0105)),art=('lens',s*.09-.085,-.066,s*.09+.085,.066),back=False)
   b.tube([(s*.172,.020,.0),(s*.262,.022,-.095),(s*.292,.018,-.235)],[(.007,.012)]*3,'frame',4,up=Y)
  b.tube([(-.030,.026,0),(0,.034,.004),(.030,.026,0)],.009,'frame',5)
 else:b.box((.34,.12,.03),'lens',0,None,1) if d==2 else 0
 b.M=b.stack.pop()
HATS={'Coast':T((0,-.060,1.690),(-9,0,3)),'Desert':T((0,-.055,1.690),(-10,0,-3)),'Dam':T((0,-.050,1.672),(-9,0,4))}
def hat(b,d):
 b.bone='head';M=HATS[WHERE];b.on(M);n=(24,12,8,6)[d]
 uv=lambda P:(lambda a,t:(a,1-P[round(t*(len(P)-1))]))
 if WHERE=='Dam':      # half a pumpkin. It was there anyway
  n=(30,15,7,6)[d];z_=[(.300,-.035),(.334,.020),(.338,.090),(.316,.170),(.262,.232),(.170,.262),(0,.236)] if d<2 else [(0,-.035),(.33,-.035),(.335,.10),(.24,.24),(0,.25)]
  b.loft([((0,0,z),X*r_,Y*r_*.97) for r_,z in z_],'hat',n,False,uv=lambda a,t:(a*1.0,1-.98*t),ring=(lambda i,a,q:(lambda f:(a*f,q*f))(1-.050*(.5+.5*cos(atan2(a,-q)*10)))) if d==0 else None)
  if d<2:turned_(b,[(.302,-.036),(.262,-.012)],'rind',n,T(s=(1,.97,1)),lambda a,t:(.5,.5))
  if d<3:b.tube([(0,0,.225),(.012,0,.300),(.055,.01,.350),(.090,.01,.352)] if d<2 else [(0,0,.22),(.05,0,.35)],[.050,.032,.030,.036] if d<2 else .04,'stem',(8,5,3)[d])
 elif d<3:
  P=[(.300,.010),(.305,.030),(.300,.110),(.284,.205),(.262,.250),(.215,.272),(0,.285)] if d<2 else [(.305,.02),(.290,.19),(.215,.27),(0,.285)]
  w=[1+.030*sin(3*tau*i/n+.6) for i in range(n)]
  if WHERE=='Desert':      # straw, with a brim for two
   P=[(.300,.010),(.303,.030),(.290,.120),(.266,.225),(.236,.285),(.170,.318),(0,.300)] if d<2 else [(.305,.02),(.275,.20),(.19,.31),(0,.30)]
  b.lathe(P,'hat',n,T(s=(1,.97,1)),uv=uv([.45,.5,.62,.80,.9,.95,1] if d<2 else [.45,.75,.95,1]),cap=False)
  Q=[(.292,.020),(.390,.010),(.520,-.026),(.585,-.008),(.574,-.030),(.500,-.054),(.285,-.012)] if d<1 and WHERE=='Desert' else [(.292,.020),(.500,-.026),(.585,-.008),(.470,-.062),(.285,-.012)] if d==1 and WHERE=='Desert' else [(.30,.04),(.58,-.02),(.54,-.065),(.29,-.02)] if d==2 and WHERE=='Desert' else [(.292,.020),(.360,-.002),(.432,-.052),(.446,-.074),(.436,-.082),(.352,-.036),(.285,-.012)] if d<1 else [(.292,.020),(.428,-.050),(.446,-.074),(.352,-.036),(.285,-.012)] if d==1 else [(.30,.04),(.44,-.06),(.43,-.085),(.29,-.02)];turned_(b,Q,'hat',n,T(s=(1,.95,1)),uv([.05,.2,.36,.42,.3,.2,.1] if d<1 else [.05,.36,.42,.2,.1] if d==1 else [.05,.36,.3,.1]))
  if d<2:b.lathe([(.306,.032),(.314,.036),(.311,.098),(.301,.102)] if d==0 else [(.314,.030),(.303,.104)],'band',n,T(s=(1,.97,1)),cap=False)
  if d==0:[b.ball((s*.292,y,.165),(.012,.016,.016),'buckle',7,4) for s in(-1,1) for y in(-.03,.03)]
 else:b.lathe([(.26,-.03),(.44,-.06),(.31,.06),(.24,.26),(0,.28)] if WHERE=='Coast' else [(.26,-.03),(.58,-.04),(.31,.06),(.22,.30),(0,.31)],'hat',n,T(s=(1,.95,1)),uv=lambda a,t:(a,.3+.6*t),cap=False)
 if d<2:turned_(b,[(.292,-.014),(0,.090)],'hat',n,T(s=(1,.95,1)),lambda a,t:(a,.1))
 b.M=b.stack.pop();shades(b,d,M@T((0,{'Coast':-.318,'Desert':-.312,'Dam':-.350}[WHERE],.120),(0,0,0))@frame_(X,V((0,.10,.995)).normalized(),V((0,-.995,.10)).normalized(),(0,0,0)))
def inward(b,make):
 # the inside of something hollow: the same shape, seen from within
 f0=len(b.f);make()
 for k in range(f0,len(b.f)):
  b.f[k].reverse()
  if b.uv[k][1]:b.uv[k][1]=b.uv[k][1][::-1]
# ---------------------------------------------------------------- melons
def melon(b,c,r,rot,d,reg='melonA',z0=0,stem=True,det=None):
 det=d if det is None else det
 if WHERE=='Dam':return pumpkin(b,c,r,rot,det,reg,z0,stem)
 n,l=((14,7),(8,5),(6,4),(5,3),(22,11))[det];b.on(T(c,rot));b.ball((0,0,0),(r*.97,r*.97,r*1.06),reg,n,l,uv=lambda u,v:(u,z0+(1-z0)*v),z0=z0)
 if stem and det<1:b.tube([(0,0,r*1.03),(r*.03,0,r*1.12),(r*.12,.0,r*1.20)],[r*.055,r*.045,r*.035],'stem',(6,4,6)[det])
 b.M=b.stack.pop()
def pumpkin(b,c,r,rot,det,reg,z0,stem):
 n,l=((20,6 if c[2]>1.9 or r>.3 else 5),(10,4),(6,4),(5,3),(40,11))[det];b.on(T(c,rot));rows=[]
 for i in range(l+1):
  t=-pi/2+pi*(z0+(1-z0)*i/l);h=sin(t);q=max(0,cos(t))**.80;q=0 if q<1e-3 else q;dip=.10*r*(abs(h)>.98);rows.append(((0,0,r*.84*h-copysign(dip,h)),X*r*1.06*q,Y*r*1.06*q))
 def ring(i,a,q):
  t=atan2(a,-q);f=1-.075*(.5-.5*cos(t*10));return a*f,q*f
 b.loft(rows,reg,n,True,uv=lambda u,v:(u,z0+(1-z0)*v),ring=ring if det<1 else None)
 if stem and det<3:b.tube([(0,0,r*.70),(r*.03,0,r*.92),(r*.14,0,r*1.06),(r*.20,0,r*1.10)] if det<1 else [(0,0,r*.7),(r*.14,0,r*1.08)],[r*.15,r*.10,r*.085,r*.10] if det<1 else r*.11,'stem',(7,3,3,7)[det])
 b.M=b.stack.pop()
# eleven, like he says: centre, radius, turn, colour. The one in the middle at the bottom only exists when they roll away, before that nobody can see it
PILE=[((.500,0,1.640),.258,(80,10,20),'melonA'),((.262,-.395,1.625),.246,(70,40,0),'melonB'),((-.262,-.395,1.630),.250,(95,-30,10),'melonA'),((-.500,.01,1.640),.260,(60,20,60),'melonB'),((-.265,.400,1.635),.252,(75,10,-40),'melonA'),((.262,.402,1.630),.250,(100,20,30),'melonB'),((0,0,1.690),.240,(0,0,0),'melonA'),
 ((-.262,-.120,2.030),.256,(75,25,-30),'melonB'),((.258,-.135,2.025),.260,(85,-10,40),'melonA'),((.010,.290,2.035),.256,(95,30,10),'melonB'),((.0,.015,2.420),.300,(82,12,-24),'melonA')]
PACK=V((0,.850,0))     # middle of the pile
def pile(d,name='basket_melons',bone='board'):
 b=B();b.bone=bone
 for i,(c,r,rot,reg) in enumerate(PILE):
  if i==6 or d==3 and i in(1,4,9):continue
  k=(1,1,1.03,1.10)[d];melon(b,V(c)+PACK,r*k,rot,d,reg,0,i in(8,10,9,7,0,3),det=d if d<2 or i>6 else 3)
 return b.make(name+'_LOD%d'%d,None,rig=ARM,sharp=60)
def oval(z,x,y,c):return ((0,c,z),X*x,Y*y)
def basket(d,name='basket',bone='board'):
 b=B();b.bone=bone;n=(26,13,8,6)[d];cy=PACK.y
 R_=[(.800,.330,.235,cy-.350),(.835,.375,.275,cy-.330),(1.05,.445,.340,cy-.225),(1.28,.520,.420,cy-.100),(1.485,.575,.485,cy)];R_=R_ if d<2 else [R_[0],R_[2],R_[4]] if d==2 else [R_[0],R_[4]];N=len(R_)-1
 b.loft([oval(*r) for r in R_],'wicker',n,False,uv=lambda u,v:(u,v*.98+.01));b.loft([oval(R_[0][0]+.004,R_[0][1]*.99,R_[0][2]*.99,R_[0][3]),(( 0,R_[0][3],R_[0][0]),X*0,Y*0)],'canedk',n,False) if d<2 else 0
 if d<2:
  for z,x,y,c,r in((1.490,.582,.492,cy,.040),(.812,.345,.252,cy-.345,.028)):b.tube([(x*sin(tau*i/k),c-y*cos(tau*i/k),z) for k in((30,12)[d],) for i in range(k)],[r*(1.12 if i%2 else .92) for i in range((30,12)[d])],'cane',(6,4)[d],up=Z,closed=True)
  pass
  # weights on the side: two handles that nobody has ever used
  for s in(-1,1):b.tube([(s*.565,cy-.13,1.44),(s*.665,cy-.10,1.40),(s*.690,cy,1.375),(s*.665,cy+.10,1.40),(s*.565,cy+.13,1.44)],.026,'rope',(6,4)[d],sm=1 if d==0 else 0)
 elif d==2:b.tube([(.60*sin(tau*i/8),cy-.505*cos(tau*i/8),1.49) for i in range(8)],.045,'cane',3,up=Z,closed=True)
 # nobody looks deeper into it than this
 v0,f0=len(b.v),len(b.f);m=b.vt((0,cy,1.45));e=[b.vt((.585*sin(tau*i/n),cy-.495*cos(tau*i/n),1.475)) for i in range(n)];[quad(b,[m,e[i],e[(i+1)%n]],'canedk',[(.5,.5),(.1,.5),(.5,.1)],Z) for i in range(n)]
 # shoulder straps
 if d<3:
  for s in(-1,1):
   P=[(s*.185,cy-.44,1.40),(s*.170,.215,1.335),(s*.172,.05,1.330),(s*.185,-.115,1.292),(s*.215,-.262,1.170),(s*.262,-.330,1.030),(s*.345,-.180,.930),(s*.345,.05,.880),(s*.255,.300,.860),(s*.20,cy-.52,.88)];P=P if d<2 else P[:1]+P[2:5]+P[6:7]+P[9:];b.tube(P,[(.036,.011)]*len(P),'strap',(6,4,3)[d],up=Y if False else X,sm=(2,0,0)[d],cap=False)
   if d==0:b.box((.082,.030,.060),'buckle',.008,T((s*.222,-.290,1.140),(-28,s*-14,s*-12)),1)
 # what he promises. Hangs on the back, for those who follow him
 if d<3:
  w,h=.40,.20
  if d<2:[b.tube([(s*.25,cy+.485,1.485),(s*.27,cy+.505,1.36)],.008,'rope',4) for s in(-1,1)]
  b.on(T((0,cy+.468,1.225),(12,0,0)));b.prism([(-w,-h),(w,-h*.97),(w*.985,h),(-w*.99,h*.96)],.018,'sign','card',.004 if d==0 else 0,frame(-X,Z,Y)@T(r=(0,0,-3)),art=('sign',-w,-h,w,h));b.M=b.stack.pop()
 return b.make(name+'_LOD%d'%d,None,rig=ARM,sharp=50)
RH=.365     # radius of the one he throws: 0.73 m here, 0.80 m in the game, because he is drawn 1.1 times as big
def held_at():M=hframe('R');return M@V((0,RH+.046,.075))
def melon_hand(d):b=B();b.bone='hand.R';melon(b,held_at(),RH,(72,0,-28),d,'melonA');return b.make('melon_hand_LOD%d'%d,None,rig=ARM,sharp=60)
def wink(d):
 # one eye shut, for aiming. His right one
 b=B();b.bone='head';c=V((-.107,-.302,1.532));b.on(T(c,(0,0,-10)));b.ball((0,0,0),(.090,.078,.100),'skin',(12,6,4)[d],(6,4,3)[d]);d==0 and b.tube([(-.080,-.034,.004),(-.045,-.070,-.018),(.0,-.0815,-.026),(.045,-.070,-.018),(.080,-.034,.004)],[.004,.009,.010,.009,.004],'lash',4,sm=0);b.M=b.stack.pop()
 if d==0:b.ball((-.150,-.300,1.440),(.075,.052,.040),'skin',8,5,rot=(0,-16,-22))
 return b.make('wink_LOD%d'%d,None,rig=ARM,sharp=60)
def dad(d):
 b=B();belly(b,d);shirt(b,d);feet(b,d);hand(b,'R',d,(.10,.06,.10,.16),'out');hand(b,'L',d,(-.01,.92,.96,.98),'in');face(b,d);hat(b,d)
 if d<2:b.bone='hand.L';M=hframe('L');b.ball(M@V((.072,-.022,.262)),(.016,.016,.022),'drop',7,5)       # a wet finger knows more than any weather report
 g=b.make('g',None,rig=ARM,sharp=50);return one('surfer-dad_LOD%d'%d,[skin_(d),g])
