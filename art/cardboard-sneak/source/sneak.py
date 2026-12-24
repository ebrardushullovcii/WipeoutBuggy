# The cardboard sneak, and the cardboard. d is the distance: 0 near to 3 far. where: coast, desert or dam.
import card
KEYS={'face':(0,0,1024,512),'torso':(0,512,512,256),'bottom':(512,512,512,256),'arm':(0,768,256,256),'skin':(256,768,256,256),'hair':(512,768,256,256),'eye':(768,768,256,256),'deck':(1024,0,512,1024),'hat':(1536,0,512,512)}
for i_,k_ in enumerate(['blush','brow','lash','white','root','gloss','trim','trim2','sole','strap','rail','fin','metal','band','flower','dark']):KEYS[k_]=(1536+128*(i_%4),512+128*(i_//4),128,128)
A_,CY_,CZ_,H_=.277,-.095,1.235,.535
def hp(x,y,v):return V((A_*x,CY_+A_*y,CZ_+H_*v))      # head space of the crowd: half heads to the side and to the back, 0 chin to 1 crown
# ---------------------------------------------------------------- his body: the crowd's, but all elbows and knees
def grown(p,w):
 # where a point of the crowd's body goes on his. w: bone -> weight, blended like the skeleton does it
 q=V((0,0,0));t=sum(w.values()) or 1
 for b,k in w.items():
  n=b.split('.')[0]
  if n in('pelvis','spine','chest'):r=V((p.x*interp([(.70,.92),(.92,.76),(1.05,.80),(1.20,.92),(1.3,1)],p.z),p.y*interp([(.70,.92),(.92,.80),(1.08,.90),(1.25,1)],p.z),p.z))
  elif n in('upperarm','forearm','thigh','calf','neck'):
   o=ARM.data.bones[b];a=o.tail_local-o.head_local;L=a.length;a.normalize();s=(p-o.head_local).dot(a);c=o.head_local+a*s;e=min(abs(s),abs(L-s)) if n!='neck' else 9;joint=exp(-(((s if n in('forearm','calf') else L-s))/.055)**2);k0={'upperarm':.78,'forearm':.86,'thigh':.74,'calf':.80,'neck':.80}[n];r=c+(p-c)*(k0+(.26 if n in('thigh','calf') else .16 if n!='neck' else 0)*joint)
  else:r=p.copy()
  q+=r*(k/t)
 return q
HL,HR=V((.361,-.247,.932)),V((-.469,-.351,1.126));EL,ER=V((.316,.037,.861)),V((-.366,-.125,.887));MX=Matrix.Diagonal((-1,1,1,1))
CR=Matrix.Translation(HR)@(MX.to_3x3()@(HL-EL)).rotation_difference(HR-ER).to_matrix().to_4x4()@Matrix.Translation(-(MX@HL))      # his right fist is his left one in a mirror, because the crowd's right hand waves
def body(d,where):
 src=D.objects['surfer-finn_LOD%d'%d];me=src.data.copy();ob=D.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 gn=[g.name for g in ob.vertex_groups];bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=[];hand=[];shorts=set()
 for f in bm.faces:
  L=[(l[uv].uv.x*4096-2048,(1-l[uv].uv.y)*4096-1024) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(q for _,q in L)/len(L);key=next((k for k,(x,y,w,h) in KEYS.items() if x<=cx<x+w and y<=cy<y+h),'');c=f.calc_center_median()
  bn=[gn[max(v[dl].items(),key=lambda q:q[1])[0]] for v in f.verts]
  gone=key in('hair','root','gloss','deck','rail','fin','hat','band','flower','strap','trim','trim2','metal') or all(b=='board' for b in bn) or (key=='brow' and c.z>1.55) or (key=='sole' and d<2) or all(b=='hand.R' for b in bn)
  if gone:out.append(f);continue
  if all(b=='hand.L' for b in bn):hand.append(f)
  if key=='bottom':shorts|=set(f.verts)
  green=bn[0]=='head' and key in('skin','blush') and c.x<-.15 and d<3
  for l,(a,q) in zip(f.loops,L):
   if key=='sole':a,q=300+(a-1536)*.5,800+(q-1024)*.3
   if a>=1536:a,q=1024+(a-1536)/2,(q-512)/2
   if green:x,y,w,h=REG['paint'];a,q=x+20+(a%64),y+20+(q%64)      # the ear got some too
   l[uv].uv=(a/2048,1-q/2048)
 bmesh.ops.delete(bm,geom=out,context='FACES')
 for v in bm.verts:
  w={gn[i]:k for i,k in v[dl].items()};z=v.co.z;p=v.co.copy()
  if v in shorts:      # wide boxers, a bit shorter than board shorts
   k=smoothstep(.80,.50,z);s=1 if p.x>0 else -1;c=V((s*.118,-.022,0));p=V((c.x+(p.x-c.x)*(1.02+.16*k),c.y+(p.y-c.y)*(1.0+.20*k),.82-(.82-z)*.76)) if abs(p.x)>.004 or z<.6 else p
   v.co=p;continue
  p=grown(p,w)
  if d<2 and any(b.startswith('foot') for b in w) and z<.13:p.z-=.030*(1-max(0,min(1,(z-.03)/.08)))        # bare feet on the ground, where the flip-flops were
  v.co=p
 # the second fist
 M=CR@MX;new={};ri=[gn.index(n) for n in('hand.R','forearm.R')]
 for f in hand:
  vs=[]
  for v in f.verts:
   if v not in new:
    n=bm.verts.new(M@v.co);n[dl][ri[0]]=v[dl].get(gn.index('hand.L'),1);k=v[dl].get(gn.index('forearm.L'),0)
    if k>.01:n[dl][ri[1]]=k
    new[v]=n
   vs.append(new[v])
  g=bm.faces.new(vs[::-1]);g.smooth=f.smooth;U=[l[uv].uv.copy() for l in f.loops][::-1]
  for l,u in zip(g.loops,U):l[uv].uv=u
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM
 if d==1:thinner(ob,(0,.96,1)[d])
 return ob
def thinner(ob,k):
 # fewer triangles, most of them kept in the face
 me=ob.data;gn=[g.name for g in ob.vertex_groups];g=ob.vertex_groups.new(name='thin');[g.add([v.index],.25 if v.co.y<-.2 and v.co.z>1.35 and abs(v.co.x)<.25 else 1,'REPLACE') for v in me.vertices];bpy.context.view_layer.objects.active=ob;ob.hide_set(False);m=ob.modifiers.new('d','DECIMATE');bpy.ops.object.modifier_move_to_index(modifier='d',index=0);m.vertex_group='thin';m.ratio=k;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['thin'])
# ---------------------------------------------------------------- hair, brows, and what he tied to his head
def leaf(b,p,dr,l,w,sw,n=5,up=None):
 p,dr=V(p),V(dr).normalized();u=V(up) if up else (Z.cross(dr).cross(dr)*-1 if abs(dr.z)<.95 else X);b.tube([p,p+dr*l*.40+u*l*.06,p+dr*l*.72+u*l*.05,p+dr*l],[(.006,.005),(w,.007),(w*.78,.006),(.003,.003)],sw,n,up=u,uv=lambda a,q:(.5+.42*sin(a*tau),q))
def head(b,d,where):
 b.bone='head'
 if d<2:
  b.ball(hp(0,.092,.72),(A_*1.05,A_*.93,A_*.80),'hair',n_(16,d,8),n_(9,d,5))
  # hair that was slept on, and then hidden behind a tree. Thick locks from the crown outward
  L=[(-66,.66,.16,.17),(-44,.79,.10,.18),(-23,.75,.05,.20),(-2,.86,.24,.17),(18,.74,.03,.21),(40,.82,.16,.18),(63,.64,.08,.18),(92,.55,.24,.19),(120,.42,.12,.21),(148,.40,.28,.20),(178,.30,.14,.22),(207,.42,.26,.20),(236,.40,.12,.21),(264,.56,.24,.19)]
  if d==1:L=[q for i,q in enumerate(L) if i%3!=1]
  for i,(a,v,o,r) in enumerate(L):
   t=radians(a);u,w=sin(t),-cos(t);k=1.18 if d==1 else 1;tw=.13*sin(i*2.4);P=[hp(u*.02,.16+w*.05,1.13),hp(u*.62,.13+w*.55,1.155+.03*sin(i*1.7)),hp(u*1.05,.10+w*.95,.96 if v>.6 else .88),hp(u*(1.09+o)+tw*w,.10+w*(1.02+o)-tw*u,v)]
   if v<.6:P.insert(3,hp(u*1.13,.10+w*1.07,(.80+v)/2))
   R_=[(r*.30,r*.30),(r*1.02,r*.62),(r*1.16,r*.60)]+([(r*1.0,r*.54)] if v<.6 else [])+[(.012,.012)];b.tube(P,[(A_*x*k,A_*y*k) for x,y in R_],'hairlt' if i%4==1 else 'hair',n_(10,d,4),up=V((u,w,.4)),sm=3 if d==0 else 1)
  for u,w,h in((-.22,.30,.42),(.16,.46,.36),(.40,.05,.26),(-.05,-.10,.22)):       # a cowlick
   if d==0:b.tube([hp(u*.6,w,1.05),hp(u,w*1.1,1.16),hp(u*1.7,w*1.25,1.10+h)],[(A_*.14,A_*.11),(A_*.13,A_*.10),(.003,.003)],'hairlt' if u>0 else 'hair',8,up=Y,sm=3)
 else:b.ball(hp(0,.15,.80),(A_*1.12,A_*1.04,A_*.76),'hair',(9,6)[d-2],(5,4)[d-2],z0=.12)
 # one brow up, one down: he thinks this is going very well
 if d<3:
  for s,q in((1,(.765,.835,.868,.852,.790)),(-1,(.690,.722,.742,.735,.700))):
   Q=[hp(s*x,y,v) for x,y,v in zip((.075,.23,.44,.62,.77),(-1.0,-1.02,-.96,-.83,-.66),q)];b.tube(Q if d<2 else Q[::2],[(.013,.011),(.021,.016),(.022,.015),(.016,.011),(.003,.003)] if d<2 else [(.022,.016)]*3,'brow',n_(8,d,4),up=Z,sm=2 if d==0 else 1)
 # tape around the head
 if d<3:
  n=n_(24,d,9);M=T(hp(0,.105,.865),(-9,5,0));q=(1.27,1.225) if d<2 else (1.19,1.12);b.on(M);b.loft([((0,0,z),X*(A_*q[0]+o),Y*(A_*q[1]+o)) for z,o in(((-.028,-.012),(-.026,.006),(.026,.006),(.028,-.012)) if d<2 else ((-.03,0),(.03,0)))],'tape',n,cap=False);b.M=b.stack.pop()
  if d==0:       # the end he couldn't tear off
   b.tube([hp(1.18,-.16,.80),hp(1.30,-.30,.795),hp(1.44,-.36,.75)],[(.027,.004)]*3,'tape',4,up=X,sm=2)
 g=n_(6,d,4)
 if where=='desert':       # a rock for camouflage, and a dry twig
  b.ball(hp(-.05,.16,1.47 if d<2 else 1.40),(.165,.150,.118),'rock',n_(9,d,5),n_(6,d,3),rot=(8,10,20),k=1.12)
  if d<2:
   b.tube([hp(-.98,-.10,.90),hp(-.70,-.02,1.28),hp(-.05,.16,1.70),hp(.66,.10,1.28),hp(.94,.02,.90)],[(.026,.007)]*5,'tape',5,sm=2-d,up=Y)
   TW=[((.98,.18,.86),(1.16,.24,1.18),(1.36,.20,1.50))]
  else:TW=[]
 else:TW=[((-.62,.52,.92),(-.78,.62,1.34),(-.66,.70,1.80)),((.72,.36,.90),(1.00,.44,1.20),(1.20,.40,1.52))]
 for i,q in enumerate(TW):
  P_=[hp(*a) for a in q]
  if d<2:b.tube(P_,[.016,.013,.007],'twig',g,sm=1)
  a,m,t=P_;dr=(t-m).normalized();side=V((dr.z,0,-dr.x));k=(1,1.25,1.7,2.2)[d]
  if d>1:leaf(b,a,(t-a).normalized(),.50,.075,'leaf',4);continue
  F=[(t,dr,1.0),(m.lerp(t,.45),(dr*.6+side),.95),(m.lerp(t,.30),(dr*.5-side),.95),(m,(dr*.25+side*1.0+Y*.3),.85),(m,(dr*.35-side*.9+Y*.4),.85)][:(5,4)[d]]
  if i==0 and d<2:F.append((a.lerp(m,.5),dr*.3-side+Y*.5,.75))
  for j,(p,v,s) in enumerate(F):leaf(b,p,v,.150*s*k,.046*s*k,('leaf','leaf2')[j%2],n_(6,d,4))
def dress(b,d,where):
 # the elastic of his boxers, an apple in his throat, and at the dam a scarf, because it's cold behind cardboard
 if d<2:
  b.bone='pelvis';b.loft([((0,-.004,z),X*r,Y*q) for z,r,q in((.790,.176,.142),(.794,.194,.158),(.832,.188,.152),(.838,.166,.134))],'band',n_(22,d,8),cap=False)
  if d==0:b.bone='neck';b.ball((0,-.180,1.268),(.022,.022,.028),'paint' if 0 else 'white',6,4) if 0 else None
 if where=='dam' and d<3:
  b.bone='chest';b.loft([((0,-.070,z),X*r,Y*q) for z,r,q in((1.205,.128,.128),(1.200,.176,.170),(1.240,.196,.186),(1.285,.180,.172),(1.305,.140,.136))],'scarf',n_(18,d,7),cap=False,uv=lambda u,v:(u,v))
  for x,l,a in((.085,.36,6),(.135,.26,-7)):
   if d==2 and x>.1:continue
   P=[(x,-.215,1.225),(x+.005,-.232,1.13),(x+.012,-.205,1.02),(x+.02,-.190,1.215-l)];b.tube(P,[(.048,.016)]*4,'scarf',n_(8,d,4),up=X if 0 else -Y,k=.6,uv=lambda u,v:(.05+.6*v,min(1,abs(1-2*u))),sm=1 if d==0 else 0)
# ---------------------------------------------------------------- the cardboard
def uvf(p,flip=False):u=(p[0]-card.X0)/(card.X1-card.X0);return (1-u if flip else u,(p[1]-card.Z0)/(card.Z1-card.Z0))
def cardboard(b,d,where):
 # one flat piece with holes: paint in front, bare at the back, corrugation all around
 O=card.outline(where,(.006,.012,.022,.055)[d]);LP=[O]+card.holes(d);y0,y1=card.PLANE-card.THICK/2,card.PLANE+card.THICK/2;b.bone='board';I=[[(b.vt((x,y0,z)),b.vt((x,y1,z))) for x,z in l] for l in LP];flat=[(p,i) for l,q in zip(LP,I) for p,i in zip(l,q)]
 for t in geometry.tessellate_polygon([[V((x,z,0)) for x,z in l] for l in LP]):
  a,c,e=[flat[i][0] for i in t];t=list(t) if (c[0]-a[0])*(e[1]-a[1])-(c[1]-a[1])*(e[0]-a[0])>0 else list(t)[::-1]
  b.fc([flat[i][1][0] for i in t],'front',[uvf(flat[i][0]) for i in t]);b.fc([flat[i][1][1] for i in t[::-1]],'back',[uvf(flat[i][0],True) for i in t[::-1]])
 s=0
 for l,q in zip(LP,I):
  n=len(l)
  for i in range(n):
   j=(i+1)%n;L=min(.98,hypot(l[j][0]-l[i][0],l[j][1]-l[i][1]));s=s if s+L<=1 else 0;b.fc([q[i][0],q[i][1],q[j][1],q[j][0]],'edge',[(s,0),(s,1),(s+L,1),(s+L,0)]);s+=L
 # a broomstick holds it up, with a lot of tape
 yb=card.PLANE+card.THICK/2;top={'coast':2.36,'desert':2.26,'dam':2.24}[where]
 if d<3:
  b.tube([(.200,yb+.018,.45),(.247,yb+.018,top-.10)],.0185,'wood',n_(8,d,4),ends=False)
 if d<2:
  for z,w,a in((.505,.26,5),(1.235,.22,-7),(1.86,.24,4)):
   M=T((.200+.047*(z-.45)/(top-.55),yb,z),(0,a,0));r=.0235;P=[(-w/2,.004),(-.040,.005),(-.022,.034),(0,.042),(.022,.034),(.040,.005),(w/2,.004)] if d==0 else [(-w/2,.004),(-.03,.036),(.03,.036),(w/2,.004)]
   b.on(M);v=[[b.vt((x,y,h)) for x,y in P] for h in(-.040,.040)]
   for i in range(len(P)-1):b.fc([v[0][i+1],v[0][i],v[1][i],v[1][i+1]],'tape',[((i+1)/len(P),0),(i/len(P),0),(i/len(P),1),((i+1)/len(P),1)])
   b.M=b.stack.pop()
 # the sign that settles it
 x,z,w,h,a=card.SIGN[where];ys=y0-.030;M=T((x,ys,z),(0,a,0));b.on(M);w2,h2=w/2,h/2;c=.02
 pts=[(-w2,-h2+.015),(-w2+.05,-h2),(w2-.03,-h2+.008),(w2,-h2+.03),(w2-.012,.02),(w2,h2-.012),(w2-.04,h2),(-w2+.03,h2-.010),(-w2,h2-.03)] if d<2 else [(-w2,-h2),(w2,-h2),(w2,h2),(-w2,h2)]
 b.prism(pts,.022,'card',side='edge' if 0 else 'card',M=FRONT(),art=None);b.M=b.stack.pop()
 for k in range(len(b.uv)-1,-1,-1):      # its front gets the letters
  if b.uv[k][0]!='card':break
  P=[M.inverted()@b.v[i] for i in b.f[k]]
  if all(q.y<-.0105 for q in P):b.uv[k]=['sign',[((q.x+w2)/w,(q.z+h2)/h) for q in P]]
 if d<2:
  N=card.NAIL[where];C_=[M@V((s*(w2-.055),-.012,h2-.045)) for s in(-1,1)];ends=[V((N[0][0],y0-.012,N[0][1])),V((N[-1][0],y0-.012,N[-1][1]))]
  for c,e in zip(C_,ends):b.tube([c,c.lerp(e,.5)+V((0,-.012,-.012)),e],.0095,'rope',n_(6,d,4),sm=1 if d==0 else 0)
  if d==0:
   for c in C_:b.ball(c,.017,'rope',7,5)
  for nx,nz in N:b.ball((nx,y0-.010,nz),(.026,.016,.026),'tape',n_(8,d,5),n_(5,d,3))
 if where=='dam' and d<3:       # some real leaves, for realism
  for i,(x,z,a,k) in enumerate(((-.62,.98,40,1),(.60,1.72,-25,1.1),(.86,1.18,-70,.95),(.20,2.20,15,1),(-.12,1.92,70,.9),(.47,1.22,-10,1.05),(-.84,.66,100,1))[:(7,5,3)[d]]):leaf(b,(x,y0-.004,z),(sin(radians(-a)),-.10,cos(radians(a))),.20*k,.062*k,'leaf2',n_(6,d,4),up=-Y)
def cutout(d,where):b=B();cardboard(b,d,where);return b.make('sneak-cutout_LOD%d'%d,None,rig=ARM,sharp=40)
LOOSE=V((0,card.PLANE,card.BOTTOM))      # the origin of the loose one: middle of its lower edge
def loose(d,where):
 b=B();cardboard(b,d,where);b.v=[p-LOOSE for p in b.v];return b.make('cutout-loose_LOD%d'%d,None,sharp=40)
# ---------------------------------------------------------------- him
def sneak(d,where):
 b=B();head(b,d,where);dress(b,d,where);g=b.make('g',None,rig=ARM,sharp=70);return one('surfer-sneak_LOD%d'%d,[body(d,where),g])
