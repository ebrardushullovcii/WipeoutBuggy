"""The Water Mine: a frame for both mouths of the mine, with winding tower, diver's helmet, dust pipe and signs.

  blender -b --factory-startup --python-exit-code 1 -P build.py          writes water-mine.blend next to this file

Metres, Z up. Cars drive in along +X. The origin is on the ground in the middle of the hall's mouth, and the frame stands in front of it.
Below, everything is drawn as you see it from the road: x to the right, y into the mine, z up. TURN brings that onto the map's axes."""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(HERE,'..','..','look')]
from brush import *
from town import SEA,SEA2,DEEP,FOAM,NIGHT,WOOD
from harbour import BRASS,RED,GOLD
from mathutils.geometry import tessellate_polygon
FONT=os.path.join(HERE,'..','..','..','screens','fonts','BowlbyOne-Regular.ttf')
F=rot('X',90)                                                          # stands a flat drawing up, facing the road
B=rot('Z',180)@F                                                       # the same, facing the mine
TURN=rot('Z',-90)
SOOT='17202c';SAND='f0c67c';SAND2='d99a58';ROPE='f3dfb4';DARK=mix(WOOD[2],'5b2233',.4);ROCK=['a8483c','c9603f','e08a55']

class Part:
 """One mesh out of four batches, one for each material. Everything is drawn with the front towards -Y and turned at the end."""
 def __init__(s,seed):s.enamel,s.brass,s.cedar,s.stone=(Batch(seed+k) for k in range(4))
 def save(s,name,mats):
  me=bpy.data.meshes.new(name);bs=[(b,m) for b,m in zip((s.enamel,s.brass,s.cedar,s.stone),mats) if b.f];v=[];f=[];k=[];sm=[];c=[]
  for i,(b,m) in enumerate(bs):n=len(v);v+=[tuple(TURN@p) for p in b.v];f+=[tuple(n+q for q in p) for p in b.f];k+=[i]*len(b.f);sm+=b.sm;c+=[np.array(q) for q in b.c];me.materials.append(m)
  me.from_pydata(v,[],f);me.polygons.foreach_set('use_smooth',sm);me.polygons.foreach_set('material_index',k)
  a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='CORNER');q=np.ones((len(me.loops),4),'f');q[:,:3]=np.concatenate(c)**2.2
  a.data.foreach_set('color',q.ravel());me.color_attributes.active_color=a;me.color_attributes.render_color_index=0;me.update();return me

def simple(P,tol):
 """Drops the points of an outline that nobody would miss."""
 def go(i,j):
  if j-i<2:return []
  a,d=P[i],P[j%len(P)]-P[i];l=d.length or 1.;q=[abs(d.x*(P[k].y-a.y)-d.y*(P[k].x-a.x))/l if d.length>1e-6 else (P[k]-a).length for k in range(i+1,j)];m=max(range(len(q)),key=q.__getitem__)
  return go(i,i+1+m)+[i+1+m]+go(i+1+m,j) if q[m]>tol else []
 far=max(range(len(P)),key=lambda k:(P[k]-P[0]).length);return [P[k] for k in [0]+go(0,far)+[far]+go(far,len(P))]
def fill(L):
 """Triangles for outlines with holes. Each outline takes its own holes along, because some letters are drawn as two overlapping shapes."""
 area=lambda q:sum(a.x*b.y-a.y*b.x for a,b in zip(q,q[1:]+q[:1]));n=[sum(map(len,L[:i])) for i in range(len(L))];T=[]
 def inside(p,q):return sum((a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x for a,b in zip(q,q[1:]+q[:1]))%2
 hole=[any(o is not q and abs(area(o))>abs(area(q)) and all(inside(p,o) for p in q) for o in L) for q in L]
 for i,q in enumerate(L):
  if hole[i]:continue
  g=[i]+[j for j in range(len(L)) if hole[j] and inside(L[j][0],q)];ids=[n[j]+k for j in g for k in range(len(L[j]))];T+=[[ids[k] for k in t] for t in tessellate_polygon([L[j] for j in g])]
 return T
def letters(b,word,size,col,M,wrap=None,width=None,tol=.024):
 """Flat letters of the game's own font, looking along +Z of M. width: scales the line to that width.
 wrap: a function that bends the drawing round something. tol: how much of the font's roundness may go, in letter heights."""
 cu=bpy.data.curves.new('t','FONT');cu.font=bpy.data.fonts.load(FONT,check_existing=True);cu.size=1.;cu.resolution_u=6;cu.fill_mode='NONE'
 o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);P=[];T=[];x=0.
 def outlines(c):
  cu.body=c;bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();to={}
  for e in me.edges:
   for i,j in (e.vertices[:],e.vertices[::-1]):to.setdefault(i,[]).append(j)
  loops=[];left=set(to)
  while left:
   i=min(left);q=[i];left.discard(i)
   while True:
    n=next((k for k in to[q[-1]] if k in left),None)
    if n is None:break
    q.append(n);left.discard(n)
   loops.append(simple([me.vertices[k].co.copy() for k in q],tol))
  return loops
 for c in word:
  if c==' ':x+=.3;continue
  L=outlines(c);lo=min(p.x for q in L for p in q);hi=max(p.x for q in L for p in q);L=[[p+V((x-lo,0,0)) for p in q] for q in L];x+=hi-lo+.07
  n=len(P);P+=[p for q in L for p in q];T+=[[n+k for k in t] for t in fill(L)]
 bpy.data.objects.remove(o);bpy.data.curves.remove(cu);a,c=[min(p[i] for p in P) for i in (0,1)],[max(p[i] for p in P) for i in (0,1)];k=width/(c[0]-a[0]) if width else size
 P=[V(((p.x-(a[0]+c[0])/2)*k,(p.y-(a[1]+c[1])/2)*k,0)) for p in P];T=[t if (P[t[1]]-P[t[0]]).cross(P[t[2]]-P[t[0]]).z>0 else t[::-1] for t in T]
 if wrap:                                                              # narrow triangles can tip over when they get bent
  Q=[wrap(p) for p in P]
  for i,t in enumerate(T):
   m=(P[t[0]]+P[t[1]]+P[t[2]])/3;up=(wrap(m+X*.01)-wrap(m)).cross(wrap(m+Y*.01)-wrap(m))
   if (Q[t[1]]-Q[t[0]]).cross(Q[t[2]]-Q[t[0]]).dot(up)<0:T[i]=t[::-1]
  P=Q
 b.add(P,T,col,False,M,0);return (c[1]-a[1])*k
def flat(b,pts,col,M):
 """A painted shape in the XY plane of M, given anticlockwise."""
 b.add([(x,y,0) for x,y in pts],[list(range(len(pts)))],col,False,M,0)
def block(b,p,d,col,M=None):
 """A plain box without chamfers, for small things."""
 x,y,z=[q/2 for q in d];P=[(p[0]+i*x,p[1]+j*y,p[2]+k*z) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
 b.add(P,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],col,False,M,.03,p)
def slab(b,outline,y0,y1,col,edge,M=None):
 """An outline in XZ, given anticlockwise when seen from -Y, as thick as y0 to y1."""
 n=len(outline);P=[(x,y0,z) for x,z in outline]+[(x,y1,z) for x,z in outline]
 b.add(P,[list(range(n)),list(range(n,2*n))[::-1]],col,False,M,0);b.add(P,[[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)],edge,False,M)
def hoop(b,r,t,M,cols,n=16,m=5):
 """A ring round the Z of M: lifebuoys, rims and frames."""
 P=[((r+t*cos(tau*j/m))*cos(tau*i/n),(r+t*cos(tau*j/m))*sin(tau*i/n),t*sin(tau*j/m)) for i in range(n) for j in range(m)]
 b.add(P,[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m] for i in range(n) for j in range(m)],[cols[(i//2)%len(cols)] for i in range(n) for j in range(m)],True,M)
def disc(r,n=20,a0=0,a1=360):return [(r*cos(radians(a0+(a1-a0)*i/n)),r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+(a1-a0<360))]

def timber(b,a,c,w,d,col,ch=.05):
 """A square beam from a to c. w: how wide it looks from the road, d: how deep."""
 a,c=V(a),V(c);t=(c-a).normalized();x=(Y.cross(t) if abs(t.y)<.9 else Z.cross(t)).normalized();y=t.cross(x);M=Matrix((x,y,t)).transposed().to_4x4();M.translation=(a+c)/2
 b.box((0,0,0),(w,d,(c-a).length),col,M,ch) if ch else block(b,(0,0,0),(w,d,(c-a).length),col,M)
def spin(b,section,n,cols,M=None,smooth=False):
 """A closed outline (radius, height), anticlockwise, turned round the Z of M."""
 m=len(section);P=[(r*cos(tau*i/n),r*sin(tau*i/n),z) for i in range(n) for r,z in section]
 b.add(P,[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m] for i in range(n) for j in range(m)],[cols[j%len(cols)] for i in range(n) for j in range(m)],smooth,M)
def rect(x,y):return [(-x,-y),(x,-y),(x,y),(-x,y)]
def bolt(b,x,y,z,r=.13,M=None):b.lathe([(r,-.03),(r,.05),(r*.55,.1)],6,[BRASS[0],BRASS[1]],(M or Matrix())@at(x,y,z)@F,False,(False,True))
def heap(b,r,h,M=None,n=12,seed=1):
 """Sand that has been poured."""
 q=Random(seed);prof=[(r,0),(r*.74,h*.36),(r*.42,h*.74),(r*.14,h)];P=[(k*(1+q.uniform(-.06,.06))*cos(tau*(i+.5*(j%2))/n),k*(1+q.uniform(-.06,.06))*sin(tau*(i+.5*(j%2))/n),z) for j,(k,z) in enumerate(prof) for i in range(n)]
 b.add(P,[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(3) for i in range(n)]+[list(range(3*n,4*n))],lambda p:mix(SAND2,SAND,min(max(p.z/h*1.3,0),1)),True,M)

# ---- The frame: 22 m free, 5 m high, at most 1.5 m deep
def frame(S,T):
 w=S.cedar
 for s in (-1,1):
  S.stone.box((s*12.05,-.72,-.85),(2.02,1.44,4.3),ROCK[0],None,.12);S.stone.box((s*12.05,-.7,1.55),(1.94,1.36,.5),ROCK[2],None,.1)
  w.box((s*11.85,-.66,4.7),(1.5,1.16,6.),WOOD[s<0],None,.1)
  for z,h,c in ((2.05,.5,FOAM),(2.6,.6,SEA),(3.12,.44,FOAM)):block(T.enamel,(s*11.85,-.66,z),(1.58,1.24,h),c)
 # one long beam. Its top falls away from the hall, so a car that leaves the roof has nothing to catch on
 prof=[(-1.12,5.1),(-.06,5.1),(-.06,7.68),(-1.12,7.32)];n=11;xs=[-13.1+26.2*i/n for i in range(n+1)]
 P=[(x,y,z) for x in xs for y,z in prof];w.add(P,[[i*4+j,i*4+4+j,i*4+4+(j+1)%4,i*4+(j+1)%4] for i in range(n) for j in range(4)]+[[3,2,1,0],[n*4,n*4+1,n*4+2,n*4+3]],[mix(WOOD[(i*5)%3],DARK,.25*(j==0)) for i in range(n) for j in range(4)]+[WOOD[1]]*2,False,None,.03,(0,-.6,6.3))
 for x in (-8.35,8.35,-11.0,11.0):
  block(T.brass,(x,-.61,6.27),(.34,1.2,2.42),BRASS[2])
  for z in (5.4,7.):bolt(T.brass,x,-1.22,z,.12)

def signs(T):
 b=T.enamel;w=T.cedar
 b.box((0,-1.23,6.6),(16.1,.22,2.98),FOAM,None,.08);K=at(0,-1.35,0)@F
 flat(b,[(-7.9,6.5),(7.9,6.5),(7.9,7.96),(-7.9,7.96)],DEEP,K);flat(b,[(-7.9,5.24),(7.9,5.24),(7.9,6.38),(-7.9,6.38)],NIGHT,K)
 letters(b,'WATER MINE',1,FOAM,K@at(-2.35,7.23,.02),None,9.9,.012);letters(b,'No. 1',1,GOLD,K@at(5.42,7.23,.02),None,4.15,.009)
 letters(b,'FOUND SO FAR:',1,FOAM,K@at(-3.0,5.81,.02),None,8.4,.013)
 # the answer gets a new plaque every time. It has always been the same one
 for k,(a,c,z) in enumerate(((4.5,WOOD[0],-1.36),(-4,SEA,-1.38),(1.8,RED,-1.4))):
  Q=at(4.75,z,5.8)@rot('Y',a)@F;block(b if k else w,(0,0,0),(4.1+.1*k,1.06+.05*k,.05),c,Q)
 flat(b,rect(2.03,.46),FOAM,Q@at(0,0,.032));letters(b,'SAND',1,RED,Q@at(0,0,.05),None,3.1,.012)
 for x in (-1.9,1.9):
  for y in (-.37,.37):T.brass.lathe([(.075,0),(.04,.06)],5,GOLD,Q@at(x,y,.03),False,(False,True))
 # for everybody who comes out again
 b.box((0,-.05,5.86),(13.4,.08,1.36),FOAM,None,.03);R=at(0,0,5.86)@B;flat(b,rect(6.55,.53),DEEP,R@at(0,0,-.006));letters(b,'NO WATER OUT HERE EITHER',1,FOAM,R@at(0,0,-.002),None,12.3,.034)
 # two emblems: tools on the left, a crossed-out drop on the right
 for s in (-1,1):
  E=at(s*9.68,-1.14,6.36)@F;b.lathe([(1.14,-.04),(1.14,.08),(1.02,.12)],18,[FOAM,FOAM],E,False,(False,False));flat(b,disc(1.02,18),SEA if s<0 else FOAM,E@at(0,0,.12))
  if s>0:
   flat(b,[(.52*cos(radians(a)),-.18+.52*sin(radians(a))) for a in range(-210,31,24)]+[(0,.78)],'2f9fd0',E@at(0,0,.14));flat(b,[(-.33,-.3),(-.2,-.46),(-.12,-.38),(-.24,-.12)],'d8fbff',E@at(0,0,.155))
   flat(b,rect(.96,.11),RED,E@at(0,0,.18)@rot('Z',-42));spin(b,[(.84,0),(1.0,0),(1.0,.09),(.84,.09)],18,[RED],E@at(0,0,.12))
  else:
   for k in (-1,1):
    Q=E@at(0,-.06,.15+.05*(k>0))@rot('Z',k*42);block(w,(0,-.05,0),(.13,1.5,.06),WOOD[1],Q)
    if k<0:flat(b,[(-.62,.46),(-.3,.68),(.3,.68),(.62,.46),(.28,.86),(-.28,.86)],FOAM,Q@at(0,0,.045))
    else:flat(b,[(-.2,.44),(.2,.44),(.22,.76),(0,.95),(-.22,.76)],GOLD,Q@at(0,0,.045))

# ---- The winding tower, on the left of the road
WHEEL=V((-12.6,-1.95,16.1));GROOVE=2.2;HOOK=WHEEL+V((GROOVE,0,-3.55))         # HOOK: where the rope holds the bucket
def tower(S,T):
 w=S.cedar
 # three courses of stone, deep enough for any hill, and a deck of planks
 for k,(z,h) in enumerate(((-.4,5.2),(3.7,3.),(6.5,2.6))):S.stone.box((-13.5,-1.93,z),(4.86-.14*k,3.66-.14*k,h),ROCK[(0,1,2)[k]],None,.14)
 for i in range(6):S.cedar.box((-15.72+.89*i,-1.98,7.98),(.88,3.92,.34),WOOD[(i*5)%3],None,.05)
 legs={}
 for y0,y1 in ((-3.42,-2.75),(-.5,-1.15)):                              # straight legs by the road, raking ones behind, as on a real headframe
  a,c=((-11.75,y0,8.1),(-11.75,y1,15.75)),((-15.45,y0,8.1),(-13.35,y1,15.75));legs[y0]=(a,c)
  timber(w,*a,.46,.46,WOOD[1],.07);timber(w,*c,.46,.46,WOOD[0],.07)
  on=lambda q,z:V(q[0]).lerp(V(q[1]),(z-q[0][2])/(q[1][2]-q[0][2]))
  for z in (10.35,14.05):timber(w,on(c,z)-X*.35,on(a,z)+X*.35,.3,.3,DARK,0)
  if y0>-1:
   for z,u in ((8.4,10.2),(10.5,13.9)):timber(T.cedar,on(a,z),on(c,u),.2,.16,WOOD[2],0);timber(T.cedar,on(c,z),on(a,u),.2,.16,WOOD[2],0)
  else:
   for p,q in ((on(c,8.4),on(a,10.2)),(on(a,8.4),on(c,10.2))):timber(T.cedar,p,q,.2,.16,WOOD[2],0)
  timber(w,(-14.15,y1,15.95),(-10.95,y1,15.95),.42,.5,WOOD[1],.06)
  for x in (-14.15,-10.95):block(T.brass,(x,y1,15.95),(.1,.52,.56),BRASS[2])
  T.brass.box((WHEEL.x,y1,16.3),(.8,.5,.4),BRASS[0],None,.06)
 for z in (10.35,14.05):
  for k in (0,1):timber(w,on(legs[-3.42][k],z),on(legs[-.5][k],z),.24,.24,DARK,0)
 # the wheel
 M=Matrix.Translation(WHEEL)@F;spin(T.enamel,[(1.98,-.27),(2.42,-.27),(2.42,-.17),(2.16,0),(2.42,.17),(2.42,.27),(1.98,.27)],24,[RED,mix(RED,'ffffff',.18),SOOT,SOOT,mix(RED,'ffffff',.18),RED,mix(RED,NIGHT,.3)],M)
 for i in range(6):timber(T.enamel,M@V((.3*cos(tau*i/6),.3*sin(tau*i/6),0)),M@V((2.02*cos(tau*i/6),2.02*sin(tau*i/6),0)),.26,.2,FOAM,0)
 T.brass.lathe([(.5,-.32),(.5,.32),(.3,.4)],10,[BRASS[1],BRASS[0]],M,False,(True,True));T.brass.tube([(WHEEL.x,-.85,WHEEL.z),(WHEEL.x,-3.15,WHEEL.z)],.16,8,BRASS[2])
 # the winch with its crank, down on the deck
 D=V((-13.75,-1.95,9.25));N=Matrix.Translation(D)@F;T.cedar.lathe([(.5,-.62),(.5,.62)],12,[ROPE],N,True,(False,False))
 for z in (-.7,.62):T.enamel.lathe([(.84,z),(.84,z+.1)],14,SEA,N,False)
 for x in (-.62,.62):timber(w,D+V((x,-1.02,-1.1)),D+V((x*.12,-1.02,.18)),.22,.2,DARK,0)
 T.brass.tube([D+V((0,.7,0)),D+V((0,-1.45,0))],.1,7,BRASS[1]);T.enamel.tube([D+V(q) for q in ((0,-1.38,0),(.62,-1.4,.3),(.62,-1.75,.3))],.09,6,[RED,FOAM])
 # one rope: drum, wheel, bucket
 path=[D+V((-.52,.0,-.05)),D+V((-.55,0,.4))]+[WHEEL+V((-GROOVE*cos(radians(a)),0,GROOVE*sin(radians(a)))) for a in range(-4,181,16)]+[WHEEL+V((GROOVE,0,-.3)),HOOK]
 T.cedar.tube(path,.065,5,ROPE)
 # notice on the stone, and who to thank
 Q=at(-13.5,-3.84,6.95)@F;block(T.enamel,(0,0,0),(4.1,1.5,.1),FOAM,Q);flat(T.enamel,rect(1.93,.63),RED,Q@at(0,0,.06));letters(T.enamel,'DIGGING',1,FOAM,Q@at(0,.29,.075),None,2.5);letters(T.enamel,'SINCE 1911',1,GOLD,Q@at(0,-.3,.075),None,3.2)

# ---- The lamp: a diver's helmet, bigger than the diver
def helmet(T,M):
 b=T.brass;n=18
 b.lathe([(1.2,-1.72),(1.62,-1.62),(1.55,-1.4),(1.2,-1.05),(1.,-.92)],n,[BRASS[2],BRASS[1],BRASS[0],BRASS[0]],M,True,(True,False),0,.82)
 b.lathe([(1.12,-1.),(1.24,-.94),(1.24,-.76),(1.1,-.7)],n,[BRASS[2],BRASS[1],BRASS[1]],M,False,(False,False))
 b.lathe([(1.08,-.72),(1.2,-.35),(1.22,.1),(1.08,.58),(.74,.98),(.3,1.17),(.05,1.19)],n,[BRASS[0],BRASS[0],BRASS[0],BRASS[1],BRASS[1],BRASS[1]],M,True,(False,True))
 for a in (-60,-25,25,60,120,180,240):q=M@rot('Z',a);T.enamel.lathe([(.12,0),(.12,.1),(.06,.16)],6,RED,q@at(0,-1.12,-1.38),False,(False,True))
 def window(Q,r,bars):
  spin(b,[(r,-.42),(r+.2,-.42),(r+.2,.1),(r+.11,.2),(r,.15)],14,[BRASS[2],BRASS[1],mix(BRASS[1],'ffffff',.3),NIGHT,NIGHT],Q)
  T.enamel.add([(0,0,.12)]+[(r*cos(tau*i/14),r*sin(tau*i/14),.06) for i in range(14)],[[0,1+i,1+(i+1)%14] for i in range(14)],lambda p:mix('fffbd0','ffd62e',min(hypot(p.x,p.y)/r,1)**2),False,Q,0)
  for k in range(bars):block(b,(0,0,.17),(2*r+.1,.09,.08),BRASS[2],Q@rot('Z',90*k))
 window(M@at(0,-1.24,.02)@F,.62,0);[window(M@rot('Z',a)@at(0,-1.2,.05)@F,.34,2) for a in (-72,72)];window(M@rot('X',-56)@at(0,-1.17,0)@F,.26,1)
 for i in range(8):a=tau*(i+.5)/8;b.lathe([(.07,0),(.05,.07)],5,GOLD,M@at(.72*cos(a),-1.42,.02+.72*sin(a))@F,False,(False,True))
 b.lathe([(.2,1.1),(.2,1.32),(.28,1.34),(.28,1.46),(.14,1.52)],8,[BRASS[1],BRASS[2],BRASS[2],BRASS[1]],M,False,(False,True))

# ---- Bucket and miner
def bucket(b,brass,M,s,col,band):
 n=14;b.lathe([(.66*s,0),(.8*s,.5*s),(.87*s,.78*s),(1.*s,1.25*s)],n,[col,band,col],M,False,(True,False));b.lathe([(1.*s,1.2*s),(1.09*s,1.2*s),(1.09*s,1.33*s),(.95*s,1.33*s),(.88*s,1.02*s)],n,[mix(col,'ffffff',.3)]*3+[mix(col,NIGHT,.4)],M,False,(False,False))
def mole(T,M):
 """He has a snorkel, because one day it will all have been worth it. Origin in the middle of the bucket's rim, facing -Y."""
 b=T.enamel;fur,light,pink='6d5268','8a6a80','f39a94'
 b.lathe([(.72,-.35),(.78,.05),(.76,.45),(.68,.85),(.5,1.18),(.24,1.36),(.05,1.4)],14,lambda p:mix(fur,light,min(max(-p.y*.7+.1,0),1)),M,True,(False,True),0,.92)
 # muzzle, nose, a mouth with two teeth
 Q=M@at(0,-.5,.42)@rot('X',84);b.lathe([(.5,-.1),(.47,.2),(.34,.46),(.2,.6),(.06,.66)],12,[light,mix(light,'ffd9c0',.35),mix(light,'ffd9c0',.55),mix(light,'ffd9c0',.55)],Q,True,(False,True),0,.8)
 N=M@at(0,-1.16,.6);b.lathe([(.05,-.15),(.17,-.1),(.21,.02),(.15,.13),(.04,.17)],10,[pink,pink,mix(pink,'ffffff',.25),mix(pink,'ffffff',.35)],N,True,(True,True))
 # the smile runs round the muzzle, well below the nose
 smile=[Q@V((.315*cos(radians(a)),.8*.315*sin(radians(a)),.5)) for a in range(-155,-24,13)];b.tube(smile,.032,4,'3b2030',None,True)
 for x in (-.075,.075):b.add([(x-.06,-1.04,.225),(x+.06,-1.04,.225),(x+.05,-1.03,.085),(x-.05,-1.03,.085),(x,-.95,.18)],[[3,2,1,0],[0,1,4],[1,2,4],[2,3,4],[3,0,4]],'fff6e6',False,M,0,(x,-1.,.16))
 # diving mask: one big pane, two hopeful eyes behind it
 K=M@at(0,-.585,.86)@rot('X',72)@Matrix.Diagonal((1.28,.86,1,1));spin(b,[(.4,-.22),(.52,-.22),(.52,.06),(.4,.06)],16,[GOLD,GOLD,mix(GOLD,'ffffff',.3),SOOT],K,False);flat(b,disc(.41,16),'a9e6ea',K@at(0,0,-.03))
 for s in (-1,1):
  E=M@at(s*.205,-.6,.875)@rot('X',72);oval=lambda r,h,x,y,z,c,m=10:flat(b,[(x+r*u,y+h*v) for u,v in disc(1.,m)],c,E@at(0,0,z))
  oval(.17,.215,0,0,0,'ffffff',12);oval(.1,.13,-s*.03,.025,.012,'20151f');oval(.035,.045,-s*.03+.035,.08,.024,'ffffff',6)
  # paws over the rim
  P=M@at(s*.66,-.62,-.17)@rot('Z',s*34);b.box((0,-.02,.03),(.46,.4,.24),pink,P,.1)
  for i in range(4):b.lathe([(.055,0),(.045,.12),(.008,.24)],5,FOAM,P@at(-.165+.11*i,-.2,-.02)@rot('X',138),True,(False,True))
  b.tube([M@V((s*.6,-.25,.18)),P@V((0,.05,.06))],[.2,.18],7,fur,None,True)
 # the strap of the mask, and a tail, for those who meet him on the roof
 q=[(k*cos(tau*i/14),.92*k*sin(tau*i/14),z) for k,z in ((.72,.77),(.71,.86),(.645,.98)) for i in range(-1,9)];b.add(q,[[j*10+i,j*10+i+1,j*10+i+11,j*10+i+10] for j in (0,1) for i in range(9)],GOLD,False,M)
 b.tube([M@V(q) for q in ((0,.6,.1),(.05,.95,.05),(.12,1.2,-.12),(.1,1.32,-.42))],[.1,.08,.06,.03],6,pink,None,True)
 b.tube([M@V(q) for q in ((.3,-.86,.2),(.62,-.72,.22),(.86,-.42,.5),(.86,-.3,1.),(.84,-.28,1.75))],.075,7,[RED,RED,RED,RED],None,True);b.lathe([(.09,0),(.09,.2)],7,FOAM,M@at(.84,-.28,1.6),False)

# ---- The pipe that drips dust, on the right
def pipe(S,T):
 b=S.brass;t=T.brass;x0,x1,y,r,top=13.,9.75,-.95,.58,11.75;c,q=(x0+x1)/2,(x0-x1)/2
 b.tube([(x0,y,-3.),(x0,y,7.2),(x0,y,9.3),(x0,y,top)],r,14,BRASS[0])
 t.tube([(x0,y,top-.25)]+[(c+q*cos(radians(a)),y,top+q*sin(radians(a))) for a in range(0,181,20)]+[(x1,y,top-.3)],r,14,BRASS[0],None,True,False)
 for p,a in (((x0,y,top-.2),0),((c,y,top+q),90),((x0,y,7.68),0)):spin(t,[(r-.05,-.2),(r+.24,-.2),(r+.24,.2),(r-.05,.2)],14,[BRASS[2],BRASS[1],BRASS[1],BRASS[1]],at(*p)@rot('Y',a))
 t.lathe([(.8,-.62),(.92,-.5),(.88,-.1),(r,0)],14,[mix(BRASS[1],'ffffff',.15),BRASS[1],BRASS[1]],at(x1,y,top-.2),False,(False,False));t.lathe([(.55,.1),(.68,-.58),(.8,-.62)],14,['5b2f22',BRASS[1]],at(x1,y,top-.2),True,(True,False))
 # the drop has been about to fall since 1911, and it is dry
 e=T.enamel;e.lathe([(.03,-2.2),(.3,-2.1),(.47,-1.8),(.42,-1.45),(.23,-1.08),(.1,-.7)],12,lambda p:mix('ffdc92',SAND2,min(max((p.z+1.75)/.9,0),1)),at(x1,y,top),True)
 # valve
 W=at(x0,y-.52,10.15)@F;t.lathe([(.26,-.1),(.26,.3),(.14,.36),(.14,.62)],8,[BRASS[1],BRASS[2],BRASS[2]],W,False);hoop(e,.66,.13,W@at(0,0,.6),[RED],16,5)
 for i in range(5):a=tau*i/5+.3;block(e,(.33,0,.6),(.56,.15,.12),mix(RED,NIGHT,.15),W@rot('Z',degrees(a)))
 t.lathe([(.2,.5),(.2,.7),(.1,.78)],8,BRASS[1],W,False)
 # the menu
 Q=at(x0+.1,y-.75,8.55)@rot('Y',-3)@F;block(e,(0,0,0),(3.1,1.36,.1),FOAM,Q);flat(e,rect(1.43,.56),DEEP,Q@at(0,0,.055));letters(e,'FRESH',1,FOAM,Q@at(0,.25,.07),None,1.75);letters(e,'DUST',1,GOLD,Q@at(0,-.27,.07),None,1.62)
 # a bucket that ran over long ago
 Q=at(x1,-.8,7.42);bucket(e,t,Q,.62,RED,FOAM);heap(e,.6,.62,Q@at(0,0,.74),12,4);heap(e,.62,.3,at(x1+1.15,-.68,7.42),10,8);heap(e,.42,.22,at(x1-1.0,-.7,7.42),8,9)

def make(mats):
 S,T=Part(10),Part(50);frame(S,T);signs(T);tower(S,T);helmet(T,at(-13.05,-4.28,12.35)@rot('Z',10)@rot('X',10));pipe(S,T)
 block(S.cedar,(-13.05,-3.75,10.52),(1.9,1.9,.24),WOOD[1])
 for x in (-13.75,-12.35):timber(S.cedar,(x,-4.45,10.4),(x,-3.2,9.3),.2,.2,DARK,0)
 top=1.26+2.5;U=Matrix.Translation(HOOK)@rot('Y',-4)@rot('Z',14)@at(0,-.1,-top)                # everything in the bucket swings with it
 bucket(T.enamel,T.brass,U,1.02,SEA,FOAM);heap(T.enamel,.96,.34,U@at(0,0,1.29),12,3);mole(T,U@at(0,-.08,1.62)@Matrix.Scale(.98,4))
 T.brass.tube([U@V((1.09*cos(radians(a)),.1+.22*sin(radians(a)),1.26+2.5*sin(radians(a)))) for a in range(0,181,20)],.06,5,BRASS[2])
 return {'Water mine portal':S.save('Water mine portal',mats),'Water mine portal • trim':T.save('Water mine portal • trim',mats)}

if __name__=='__main__':
 bpy.ops.wm.read_factory_settings(use_empty=True)
 paint=painted('Redwater enamel',.98,.42,0,.014);brass=painted('Redwater brass',.7,.27,0,.01);brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35;cedar=painted('Redwater cedar',1.5,.66,0,.024);stone=painted('Redwater stone',.43,.82,0,.05)
 s=bpy.context.scene;s.name='Water mine'
 for n,m in make((paint,brass,cedar,stone)).items():
  o=bpy.data.objects.new(n,m);s.collection.objects.link(o);o['solid']=0 if 'trim' in n else 1
  print('%-28s %5d triangles, %d materials'%(n,sum(len(p.vertices)-2 for p in m.polygons),len(m.materials)))
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('SAVE_AS') or os.path.join(HERE,'water-mine.blend'),compress=True)
