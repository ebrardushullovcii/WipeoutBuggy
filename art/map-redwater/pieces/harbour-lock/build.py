"""The Harbour Lock: a canal lock in the middle of the desert, still waiting for its water. Metres, Z up, cars drive through along X.

  blender -b --factory-startup --python-exit-code 1 -P build.py          writes harbour-lock.blend next to this file

Three meshes: 'Harbour lock' stops the car, 'Harbour lock • trim' is only to look at, and the game lifts 'LOCK • rising barrier' by 6.2 m."""
import bpy,sys,os,re
HERE=os.path.dirname(os.path.abspath(__file__));LOOK=os.path.join(HERE,'../../look');sys.dont_write_bytecode=True;sys.path.insert(0,LOOK)
bpy.ops.wm.read_factory_settings(use_empty=True)
from brush import *
from town import SEA,SEA2,DEEP,FOAM,WOOD,NIGHT,TILE,CLAY,ring
from harbour import BRASS,RED,GOLD
from mathutils.geometry import delaunay_2d_cdt
FOOT=['8b3036','c9583a','a8443a'];DUSK='5b2233'
OPEN=10.5;CLEAR=11.;LIFT=6.2                                           # half the opening, its free height, how far the game lifts the barrier
font=bpy.data.fonts.load(os.path.join(HERE,'../../../screens/fonts/BowlbyOne-Regular.ttf'))
def face(s,x=0.,y=0.,z=0.):
 """A wall that looks along +X (s=1) or -X (s=-1): first to the right, then up, then out of the wall."""
 return at(x,y,z)@rot('Z',90*s)@rot('X',90)
def plate(b,M,u,v,w,h,d,col,lo=0.,ch=0.):
 """A board on a wall, without the back that nobody sees. u, v: its middle, ch: cut edges."""
 if not ch:b.add([(u+i*w/2,v+j*h/2,z) for z in (lo,lo+d) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[[4,5,6,7]]+[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)],[col]+[mix(col,'ffffff',.15)]*4,False,M,.015);return
 e=min(ch,w*.3,h*.3,d*.6);P=[(u+i*(w/2-q),v+j*(h/2-q),z) for q,z in ((0,lo),(0,lo+d-e),(e,lo+d)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 F=[[8,9,10,11]]+[[4*r+i,4*r+(i+1)%4,4*r+4+(i+1)%4,4*r+4+i] for r in (0,1) for i in range(4)];b.add(P,F,[col]*5+[mix(col,'ffffff',.22)]*4,False,M,.015)
def mark(b,M,u,v,w,h,z,col):
 """A stroke of paint, just above the board."""
 b.add([(u+i*w/2,v+j*h/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3]],col,False,M,.015)
def simple(P,tol):
 """Fewer points on a closed outline: everything closer than tol to a straight line goes."""
 def cut(Q):
  if len(Q)<3:return Q[:1]
  a,b=Q[0],Q[-1];d=b-a;L=d.length;far=[abs(d.x*(q.y-a.y)-d.y*(q.x-a.x))/L if L>1e-9 else (q-a).length for q in Q[1:-1]];i=max(range(len(far)),key=far.__getitem__)
  return cut(Q[:i+2])+cut(Q[i+1:]) if far[i]>tol else Q[:1]
 n=len(P);turn=lambda i:(P[i]-P[i-1]).angle(P[(i+1)%n]-P[i],0.);K=[i for i in range(n) if turn(i)>.6]    # sharp corners always stay, or an H turns into an N
 if len(K)<2:K=[0,max(range(n),key=lambda i:(P[i]-P[0]).length)]
 return [q for a,b in zip(K,K[1:]+[K[0]+n]) for q in cut([P[i%n] for i in range(a,b+1)])]
def words(b,M,parts,width,height,u=0.,v=0.,d=.06,sides=False,tol=.035):
 """One line in the game's own letters, fitted into width x height. parts: (text, colour) one after the other. sides: letters as thick as d."""
 cu=bpy.data.curves.new('t','FONT');cu.body=''.join(t for t,_ in parts);cu.font=font;cu.size=1;cu.space_character=1.04;n=0
 for i,(t,_) in enumerate(parts):
  cu.materials.append(None)
  for c in cu.body_format[n:n+len(t)]:c.material_index=i
  n+=len(t)
 o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();out=[]
 for q in o.to_curve(bpy.context.evaluated_depsgraph_get()).splines:
  B=q.bezier_points;P=[]
  for i,e in enumerate(B):f=B[(i+1)%len(B)];P+=[e.co*(1-t)**3+e.handle_right*3*t*(1-t)**2+f.handle_left*3*t*t*(1-t)+f.co*t**3 for t in (0,.25,.5,.75)]
  Q=[]
  for r in P:
   if not Q or (r-Q[-1]).length>.012 and (r-Q[0]).length>.012:Q.append(r)                            # no spurs
  P=Q
  if max((r-P[0]).length for r in P)>.03:out.append((q.material_index,simple(P,tol)))        # the font has a few crumbs
 o.to_curve_clear();bpy.data.objects.remove(o);bpy.data.curves.remove(cu);A=[p for _,Q in out for p in Q]
 lo=[min(p[i] for p in A) for i in (0,1)];hi=[max(p[i] for p in A) for i in (0,1)];k=min(width/(hi[0]-lo[0]),height/(hi[1]-lo[1]));put=lambda p,z:(u+(p.x-(lo[0]+hi[0])/2)*k,v+(p.y-(lo[1]+hi[1])/2)*k,z)
 for i,(_,col) in enumerate(parts):
  L=[Q for m,Q in out if m==i];E=[];rings=[]
  for Q in L:rings.append(list(range(len(E),len(E)+len(Q))));E+=[q.to_2d() for q in Q]
  E,_,T,*_=delaunay_2d_cdt(E,[],rings,1,1e-6);inside=lambda x,y:sum((Q[j].y>y)!=(Q[j-1].y>y) and x<(Q[j-1].x-Q[j].x)*(y-Q[j].y)/(Q[j-1].y-Q[j].y)+Q[j].x for Q in L for j in range(len(Q)))%2
  F=[f if (E[f[1]]-E[f[0]]).cross(E[f[2]]-E[f[0]])>0 else f[::-1] for f in T if inside(*(sum((E[q] for q in f),V((0,0)))/3))];b.add([put(p,d) for p in E],F,col,False,M,0)
  if not sides:continue
  for Q in L:
   n=len(Q);S=[]
   for j in range(n):                                                 # the side looks away from the ink
    a,c=Q[j],Q[(j+1)%n];m=(a+c)/2;e=(c-a).normalized()*1e-4;assert inside(m.x-e.y,m.y+e.x)!=inside(m.x+e.y,m.y-e.x);S.append([j,(j+1)%n,n+(j+1)%n,n+j][::1 if inside(m.x-e.y,m.y+e.x) else -1])
   b.add([put(p,z) for z in (0,d) for p in Q],S,mix(col,DUSK,.25),False,M,0)
def tiers(b,x,y,levels,cols):
 """Square rings on top of each other: (half depth, half width, height) from the bottom up. Closed at both ends."""
 P=[(x+i*a,y+j*c,z) for a,c,z in levels for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))];n=len(levels)
 F=[[4*r+i,4*r+(i+1)%4,4*r+4+(i+1)%4,4*r+4+i] for r in range(n-1) for i in range(4)]+[[3,2,1,0],[4*n-4+i for i in range(4)]]
 b.add(P,F,[cols[r%len(cols)] for r in range(n-1) for i in range(4)]+[cols[0],cols[(n-2)%len(cols)]],False,None,.02)
def tiled(b,x,y,hx,hy,z,h,cols):
 """A chunky roof in three layers of tiles, each with a lip."""
 L=[];C=[]
 for k in range(3):
  a,c=1-k*.31,1-(k+1)*.31+.05;q=h/3
  L+=[(hx*a,hy*a+(hy-hx)*(1-a)*.5,z+k*q),(hx*a,hy*a+(hy-hx)*(1-a)*.5,z+k*q+.16),(hx*c-.02,hy*c+(hy-hx)*(1-c)*.5-.02,z+(k+1)*q)];C+=[mix(cols[k%len(cols)],'ffd79c',.35),cols[k%len(cols)],mix(cols[k%len(cols)],DUSK,.4)]
 tiers(b,x,y,L,C)
def buoy(b,M,r=.62,t=.15):
 """The kit's lifebuoy, with fewer sides."""
 n,m=12,4;P=[((r+t*cos(tau*j/m))*cos(tau*i/n),(r+t*cos(tau*j/m))*sin(tau*i/n),t*sin(tau*j/m)) for i in range(n) for j in range(m)]
 b.add(P,[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m] for i in range(n) for j in range(m)],[(FOAM,RED)[(i//3)%2] for i in range(n) for j in range(m)],True,M)

# ---- What stops the car: two towers and the bridge
HALF=[(1.8,1.40),(4.2,1.35),(7.6,1.24),(10.2,1.28),(11.,1.42)]          # the clay walls lean in a little and flare out at the top
half=lambda z:float(np.interp(z,*zip(*HALF)))
def tower(stone,clay,s):
 y=12*s
 tiers(stone,0,y,[(1.5,1.5,-4.),(1.5,1.5,.05)],[FOOT[0]])                # goes on under the sand
 for z0,z1,c in ((.05,.95,FOOT[1]),(.95,1.8,FOOT[2])):stone.box((0,y,(z0+z1)/2),(3.,3.,z1-z0),c,None,.1)
 side=6;col=[]                                         # one ring of points: six pieces a side and a cut corner
 for q in range(4):col+=[(q,-1+2*i/side) for i in range(side+1)]
 n=len(col);tide=lambda i:3.55+.34*sin(tau*i*4/n);rows=[lambda i:1.8,lambda i:tide(i)-.26,tide,lambda i:5.6,lambda i:7.6,lambda i:10.2,lambda i:11.]
 P=[]
 for f in rows:
  for i,(q,u) in enumerate(col):z=f(i);h=half(z);a,c=u*(h-.26),h;t=radians(90*q);P.append((a*cos(t)+c*sin(t),y+a*sin(t)-c*cos(t),z))
 tone=[lambda p:mix(DEEP,SEA,min(max((p.z-1.8)/1.6,0),1)),FOAM,mix(CLAY[0],'8f4a45',.18),CLAY[0],mix(CLAY[0],'ffe3b4',.16),mix(CLAY[0],'ffe3b4',.3)]
 for r in range(len(rows)-1):clay.add(P,[[r*n+i,r*n+(i+1)%n,r*n+n+(i+1)%n,r*n+n+i] for i in range(n)],tone[r],False,None,.03)
 tiers(clay,0,y,[(1.42,1.42,CLEAR),(1.78,1.78,11.35),(1.78,1.78,11.75),(1.4,1.4,11.9),(1.32,1.32,13.45)],[FOAM,FOAM,mix(FOAM,'ffffff',.3),SEA])
 tiled(clay,0,y,1.95,1.95,13.4,1.75,TILE)
def bridge(wood):
 """Planks on two beams, just above the free opening."""
 e=10.65;n=18;xs=(-1.4,1.4);z0,z1=CLEAR+.12,12.;P=[(x,-e+2*e*i/n,z) for i in range(n+1) for x in xs for z in (z0,z1)];F=[];C=[]
 for i in range(n):
  a=4*i;d=a+4;c=mix(WOOD[(i*7)%3],GOLD,.08*(i%2));F+=[[a,d,d+2,a+2],[a+1,a+3,d+3,d+1],[a,a+1,d+1,d],[a+2,d+2,d+3,a+3]];C+=[c]*4
 wood.add(P,F,C,False,None,.05)
 for x in (-1.15,1.15):wood.box((x,0,CLEAR+.13),(.42,2*e,.2),mix(WOOD[2],DUSK,.3),None,.05)
def solid():
 stone,clay,wood=Batch(1),Batch(2),Batch(3)
 for s in (-1,1):tower(stone,clay,s)
 stone.shade(-.5,1.6,.72);bridge(wood);return {'stone':stone,'clay':clay,'cedar':wood}

# ---- Only to look at
def duck(b,M,k=1.):
 """The float in the water gauge. Sits at zero and points at it with its beak. Looks along +X of M."""
 def egg(c,r,n,m,col):b.add([(c[0]+r[0]*cos(tau*i/n)*sin(pi*j/m),c[1]+r[1]*cos(pi*j/m),c[2]+r[2]*sin(tau*i/n)*sin(pi*j/m)) for j in range(m+1) for i in range(n)],[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in range(m) for i in range(n)],col,True,M@Matrix.Scale(k,4),.0,c)
 Y1='ffc52e';egg((0,0,.1),(.5,.31,.36),8,4,Y1);egg((.2,.46,.12),(.29,.28,.28),7,4,Y1);egg((-.1,.06,.38),(.27,.17,.12),6,3,mix(Y1,'e8862a',.4))
 b.add([(-.38,.06,.0),(-.34,.1,.26),(-.76,.4,.12),(-.38,.3,.1)],[[0,1,2],[1,3,2],[3,0,2],[0,3,1]],Y1,False,M@Matrix.Scale(k,4),0,(-.4,.17,.1))
 b.add([(.42,.55,.0),(.42,.55,.25),(.42,.36,.25),(.42,.36,.0),(.72,.43,.12)],[[0,1,4],[1,2,4],[2,3,4],[3,0,4],[0,1,2,3]],'f0662c',False,M@Matrix.Scale(k,4),0,(.45,.45,.12))
 b.lathe([(.085,-.05),(.07,.05)],8,'ffffff',M@Matrix.Scale(k,4)@at(.3,.55,.345),False,(False,True));b.lathe([(.045,.05),(.035,.075)],6,NIGHT,M@Matrix.Scale(k,4)@at(.325,.55,.345),False,(False,True))
def gauge(b,s,y):
 """How deep the water is. A slot with a duck in it, and it's at zero."""
 M=face(s,s*1.12,y);plate(b,M,0,6.65,2.12,7.9,.46,FOAM,0,.09);W=M@at(0,0,.46)
 plate(b,W,0,9.95,1.94,.86,.06,DEEP);words(b,W@at(0,0,.06),[('WATER',FOAM)],1.7,.55,0,9.95,.03)
 u=-.52;mark(b,W,u,6.1,.74,6.5,.03,NIGHT);mark(b,W,u,6.1,.12,6.3,.055,mix(NIGHT,SEA2,.5))
 for k in range(6):
  v=3.5+1.12*k
  words(b,W,[(str(k*2),RED if k==0 else NIGHT)],.8,.74 if k<5 else .56,.5,v,.05)
  if k<5:mark(b,W,.02,v+.56,.3,.1,.025,NIGHT)
 duck(b,W@at(u-.02,3.16,.3),.92)
def dial(b,s,y):
 """The second opinion: also zero."""
 M=face(s,s*1.32,y,12.68);b.lathe([(.7,-.05),(.7,.16),(.58,.2)],12,BRASS[1],M,False,(False,False));b.add([(.58*cos(tau*i/12),.58*sin(tau*i/12),.2) for i in range(12)],[list(range(12))],FOAM,False,M)
 for i in range(5):t=radians(210-60*i);mark(b,M@at(.44*cos(t),.44*sin(t),.195)@rot('Z',degrees(t)),0,0,.18,.07,.025,NIGHT)
 plate(b,M@at(0,0,.2)@rot('Z',210),.2,0,.52,.1,.04,RED);b.lathe([(.11,.19),(.09,.28)],7,NIGHT,M,False,(False,True))
def wheel(b,s):
 """Opens the lock. Nobody has turned it since 1911."""
 M=at(0,13.2*s,6.)@rot('X',-90*s);b.lathe([(.42,-.05),(.42,.3),(.2,.36),(.2,.95)],10,[BRASS[1],BRASS[0],BRASS[2]],M,False,(False,True));W=M@at(0,0,.8);n=14
 P=[((1.15+.17*cos(tau*j/4))*cos(tau*i/n),(1.15+.17*cos(tau*j/4))*sin(tau*i/n),.17*sin(tau*j/4)) for i in range(n) for j in range(4)];b.add(P,[[i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4] for i in range(n) for j in range(4)],RED,True,W)
 for i in range(5):t=tau*i/5+.3;b.tube([(.1*cos(t),.1*sin(t),0),(1.1*cos(t),1.1*sin(t),0)],.1,4,mix(RED,DUSK,.18),W,True,False)
 b.lathe([(.32,-.1),(.3,.2)],9,GOLD,W,False)
def cabin(b,y):
 """The keeper is in. The keeper is asleep. His boots are on the window sill."""
 hx,hy,z0,z1=1.25,2.75,12.,15.2;b.box((0,y,(z0+z1)/2),(2*hx,2*hy,z1-z0),FOAM,None,.12);b.box((0,y,13.),(2*hx+.1,2*hy+.1,.5),SEA,None,.05);tiled(b,0,y,1.95,3.45,15.1,1.5,[SEA,SEA2,SEA])
 for s in (-1,1):
  M=face(s,s*hx,y);a=-1.35                                              # the window on the left, the sign on the right
  plate(b,M,a,14.15,2.2,1.62,.12,WOOD[1]);plate(b,M,a,14.15,1.86,1.28,.02,NIGHT,.12);plate(b,M,a,13.36,2.4,.16,.42,WOOD[2])
  for q in (-.42,.42):
   T=M@at(a+q,13.6,.12)@rot('Z',-q*40)@Matrix.Diagonal((1.25,1.22,1.,1.));b.tube([(0,.12,z) for z in (-.1,.08,.18,.32)],.15,6,[FOAM,RED,FOAM],T,True,False)
   L=[(-.12,-.2),(.12,-.2),(.2,-.06),(.15,.2),(.26,.58),(.12,.88),(-.12,.88),(-.26,.58),(-.15,.2),(-.2,-.06)];n=10
   b.add([(u*f,(v-.3)*f+.3,w) for w,f in ((.26,.8),(.47,1.),(.62,1.),(.66,.92)) for u,v in L],[[r*n+i,r*n+(i+1)%n,r*n+n+(i+1)%n,r*n+n+i] for r in range(3) for i in range(n)]+[[3*n+i for i in range(n)],list(range(n))[::-1]],[RED]*n+[GOLD]*2*n+[GOLD,RED],False,T,.02)
   for v,o in ((-.06,.2),(.42,.26),(.62,.3)):mark(b,T@at(0,0,.66),0,v,o,.1,.012,'b8742c')
  plate(b,M,1.3,14.12,2.34,1.7,.14,DEEP);W=M@at(0,0,.14);words(b,W,[('BACK AT',FOAM)],2.0,.52,1.3,14.52,.04);words(b,W,[('HIGH TIDE',GOLD)],2.1,.58,1.3,13.78,.04)
 for s in (-1,1):buoy(b,at(0,y+s*(hy+.05),14.1)@rot('X',-90*s))
 b.lathe([(.26,15.6),(.26,17.),(.36,17.05),(.36,17.3)],9,[RED,FOAM,FOAM],at(.4,y+1.6),False)
def light(b,y):
 """Has been red for a while."""
 b.lathe([(.5,11.95),(.42,12.3),(.28,12.4),(.28,12.95)],8,NIGHT,at(0,y),False,(False,False));b.box((0,y,14.72),(.94,2.,4.),GOLD,None,.12,1.04)
 for s in (-1,1):
  M=face(s,s*.47,y)
  plate(b,M,0,14.72,1.6,3.6,.08,NIGHT)
  for k,(c,hi) in enumerate((('ff2a18','ff6a48'),('7a5426','8f6a34'),('23533f','356b52'))):
   L=M@at(0,15.87-1.15*k,.08);n=10;R=[(.47,0.),(.33,.12),(.0,.17)];b.add([(r*cos(tau*i/n),r*sin(tau*i/n),z) for r,z in R[:2] for i in range(n)]+[(0,0,.17)],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i,n+(i+1)%n,2*n] for i in range(n)],[c]*n+[mix(c,hi,.75)]*n,False,L,.0)
   m=5;A=[radians(-8+196*i/m) for i in range(m+1)];P=[(r*cos(t),r*sin(t),(.0 if w==0 else .18+.42*max(0,sin(t)))) for r in (.58,.5) for w in (0,1) for t in A];q=m+1
   F=[]
   for i in range(m):F+=[[i,i+1,q+i+1,q+i],[2*q+i,3*q+i,3*q+i+1,2*q+i+1],[q+i,q+i+1,3*q+i+1,3*q+i]]
   F+=[[0,q,3*q,2*q],[m,2*q+m,3*q+m,q+m]];b.add(P,F,mix(NIGHT,'6f8fae',.18),False,L,.0)
def rod(b,y):
 """The keeper fishes, too. This is the best catch so far."""
 b.lathe([(.16,12.),(.16,13.1),(.1,13.2)],7,WOOD[0],at(-1.0,y),False);b.tube([(-1.,y,12.7),(-2.2,y,14.9),(-3.1,y,15.9),(-3.7,y,16.1)],[.09,.07,.05,.03],5,WOOD[1]);b.tube([(-3.68,y,16.1),(-3.68,y,14.95)],.022,3,FOAM,None,False)
 M=face(-1,-3.68,y,14.9);bone='fff6e0'                                  # a fish, or what the desert left of it
 b.add([(-.0,.06,0),(-.26,-.28,0),(-.2,-.46,0),(.2,-.46,0),(.26,-.28,0),(0,-.2,.13),(0,-.2,-.13)],[[0,1,5],[1,2,5],[2,3,5],[3,4,5],[4,0,5],[1,0,6],[2,1,6],[3,2,6],[4,3,6],[0,4,6]],bone,False,M,0,(0,-.25,0))
 for z in (.1,-.1):plate(b,M@at(0,-.24,z)@(rot('Y',180) if z<0 else at(0,0,0)),.0,0,.1,.1,.05,NIGHT)
 b.tube([(0,-.4,0),(0,-1.4,0)],.05,5,bone,M)
 for i,w in enumerate((.34,.28,.2)):b.box((0,-.64-.22*i,0),(2*w,.09,.09),bone,M,.02)
 b.add([(0,-1.3,.05),(-.27,-1.66,.04),(.27,-1.66,.04),(0,-1.3,-.05),(-.27,-1.66,-.04),(.27,-1.66,-.04)],[[0,1,2],[3,5,4],[0,3,4,1],[1,4,5,2],[2,5,3,0]],bone,False,M,0,(0,-1.5,0))
def trim():
 b,br=Batch(11),Batch(12)
 for s in (-1,1):
  for y in (-12,12):gauge(b,s,y);dial(br,s,y)
  M=face(s,s*1.4,0);plate(b,M,0,12.07,17.6,1.86,.2,FOAM,0,.07);plate(b,M,0,12.07,17.2,1.48,.06,DEEP,.2);plate(b,face(-s,s*1.4),0,12.49,17.6,1.02,.05,WOOD[1]);words(b,M@at(0,0,.26),[('PLEASE WAIT FOR ',FOAM),('WATER',GOLD)],16.2,1.04,0,12.07,.07,True,.021)
  for x in (-.72,.72):tiers(br,x,s*10.68,[(.1,.18,1.8),(.1,.18,11.)],[BRASS[0]])     # rails for the barrier, inside the tower's depth
  wheel(br,s)
 b2=Batch(13)
 for y in (-12,12):br.lathe([(.12,15.),(.16,15.2),(.36,15.45),(.36,15.65),(.2,15.9),(.0,15.98)],7,BRASS[1],at(0,y),False,(False,False))
 cabin(b,3.4);light(b,-3.2);rod(b2,8.);plate(b,face(-1,-.2,-6.4),0,14.5,3.1,1.7,.2,FOAM);plate(b,face(1,-.2,-6.4),0,14.5,3.1,1.7,.2,FOAM)
 for s in (-1,1):
  M=face(s,-.2+.2*s,-6.4);words(b,M,[('RED SINCE',RED)],2.7,.5,0,14.9,.04);words(b,M,[('1911',NIGHT)],2.4,.72,0,14.15,.04)
 for y in (-7.5,-5.3):b2.tube([(-.2,y,11.95),(-.2,y,13.8)],.12,6,WOOD[1],None,True,False)
 return {'enamel':b,'brass':br,'cedar':b2}

# ---- The gate itself, bottom edge at 0
def barrier():
 b,w,br=Batch(21),Batch(22),Batch(23);n=22;u0=-9.8;d=2*9.8/n
 for s in (-1,1):                                                     # planks, every other one a little back
  P=[];F=[];C=[]
  for i in range(n):
   x=s*(.31,.35)[i%2];c=mix(WOOD[(i*7)%3],FOAM,.1);P+=[(x,u0+d*(i+q),z) for q in (0,1) for z in (.4,4.)];F.append([4*i,4*i+2,4*i+3,4*i+1][::s]);C.append(c)
   if i:F.append([4*i-2,4*i,4*i+1,4*i-1][::s]);C.append(mix(c,DUSK,.55))
  w.add(P,F,C)
 b.box((0,0,.25),(1.,19.7,.5),DEEP,None,.07)
 for s in (-1,1):b.box((0,s*10.15,2.25),(.94,.7,4.5),SEA,None,.08)
 m=20;L=19.6                                                           # the top beam, in slanted stripes
 P=[];rows=[(-.5,3.92),(-.5,4.42),(-.42,4.5),(.42,4.5),(.5,4.42),(.5,3.92)]
 off=lambda x,z:(z-4.2)*.9
 for i in range(m+1):
  for x,z in rows:P.append((x,-L/2+L*i/m+(0 if i in (0,m) else off(x,z)),z))
 F=[[6*i+j,6*i+(j+1)%6,6*i+6+(j+1)%6,6*i+6+j] for i in range(m) for j in range(6)]+[[5,4,3,2,1,0],[6*m+j for j in range(6)]];b.add(P,F,[(RED,FOAM)[i%2] for i in range(m) for j in range(6)]+[RED,FOAM],False,None,.01,None)
 for s in (-1,1):
  M=face(s,s*.33,0);k=24                                                # a wave cut from a board, foam on top
  top=lambda u:1.12+.2*sin(u*tau/3.27)+.05*sin(u*tau/1.4);U=[-9.8+19.6*i/k for i in range(k+1)]
  b.ribbon([(u,.5,.12) for u in U],[(u,top(u)-.2,.12) for u in U],lambda p:SEA,M);b.ribbon([(u,top(u)-.2,.12) for u in U],[(u,top(u),.12) for u in U],FOAM,M);b.ribbon([(u,top(u),.12) for u in U],[(u,top(u),.0) for u in U],'ffffff',M)
  W=face(s,s*.35,0);plate(b,W,0,2.62,12.9,2.1,.06,FOAM,-.04,.03);words(b,W@at(0,0,.02),[('SHIPS ',DEEP),('ONLY',RED)],12.2,1.62,0,2.62,.09,True,.011)
  for u in (-8.2,8.2):buoy(b,face(s,s*.37,s*u,2.62),.78,.125)
  for u in (-10.15,10.15):
   for v in (.7,2.25,3.8):br.lathe([(.18,-.05),(.18,.0)],6,BRASS[1],face(s,s*.5,s*u,v),False,(False,True))
 return {'enamel':b,'cedar':w,'brass':br}

# ---- Same numbers as in look/build.py, so both files hold the same materials
MATS=dict(clay=('Redwater clay',.55,.8,0,.03),enamel=('Redwater enamel',.98,.42,0,.014),cedar=('Redwater cedar',1.5,.66,0,.024),stone=('Redwater stone',.43,.82,0,.05),brass=('Redwater brass',.7,.27,0,.01));mats={}
def save(name,parts,hard):
 one=Batch();slot=[];used=[]
 for k,b in parts.items():
  if k not in mats:
   mats[k]=painted(*MATS[k])
   if k=='brass':mats[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35
  o=len(one.v);one.v+=b.v;one.f+=[tuple(o+q for q in f) for f in b.f];one.c+=b.c;one.sm+=b.sm;slot+=[len(used)]*len(b.f);used.append(k)
 me=one.save(name,mats[used[0]])
 for k in used[1:]:me.materials.append(mats[k])
 me.polygons.foreach_set('material_index',slot);me.update();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob['solid']=hard;return ob
if __name__=='__main__':
 s=bpy.context.scene;s.name='Harbour lock';s.unit_settings.system='METRIC'
 save('Harbour lock',solid(),1);save('Harbour lock • trim',trim(),0);save('LOCK • rising barrier',barrier(),1)
 bpy.data.fonts.remove(font)
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True);tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons);print('TRIANGLES',{o.name:tri(o.data) for o in s.objects},sum(tri(o.data) for o in s.objects))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'harbour-lock.blend'),compress=True)
