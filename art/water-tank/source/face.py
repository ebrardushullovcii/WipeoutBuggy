# ---------- goggles and mood. The whole rig turns around local Z; eyes and lids are children
EZ=16.5;GO=Z*EZ;ER=2.5;RS=3.4
EY=[]
for s in(-1,1):
 C=rd(s*16.4)*11.95+Z*EZ;n=rd(s*10);U=Z.cross(n);EY.append((s,C,n,U,C-n*(sqrt(RS*RS-ER*ER)-.12)))
def onsph(e,x,y,R):s,C,n,U,C0=e;return C0+U*x+Z*y+n*sqrt(max(0,R*R-x*x-y*y))
def goggles():
 start()
 for e in EY:
  s,C,n,U,C0=e;N=32;rows=[]
  def circ(r,dd):return [C+U*r*cos(tau*i/N)+Z*r*sin(tau*i/N)+n*dd for i in range(N)]
  def drop(ps,R):
   out=[]
   for p in ps:
    a=n.x**2+n.y**2;b=-(p.x*n.x+p.y*n.y);c=p.x**2+p.y**2-R*R;t=(-b-sqrt(max(0,b*b-a*c)))/a;out.append(p-n*t)
   return out
  join([drop(circ(3.12,0),11.02),drop(circ(3.2,0),11.12),drop(circ(3.05,0),11.3)],rub,N,True,False)
  join([drop(circ(2.98,0),11.15),circ(2.92,-.35)],yellow,N,True,False)
  lat(C,n,[(-.45,2.9),(-.38,3.12),(-.05,3.16),(.1,3.0),(.12,2.86)],blue,N,False)
  ring(C+n*.06,n,2.78,.33,yellow,40,10)
  pins(C+n*.3,n,2.8,10,.1,blue)
  # eyeball
  rows=[[onsph(e,r*cos(tau*i/N),r*sin(tau*i/N),RS) for i in range(N)] for r in(2.62,2.2,1.6,.9,.02)];join(rows,ivory,N,True,False)
 # bridge
 a,b=EY[0][1],EY[1][1]
 for z in(.38,-.38):sweep(catmull([a+V((2.6,-.05,z)),V((0,(a.y+b.y)/2-.55,EZ+z*1.15)),b+V((-2.6,-.05,z))],5),.24,blue,8)
 # side lugs
 for s in(-1,1):box(P(s*34.5,11.42,EZ),(1.1,1.7,.7),blue,.1,(tn(s*34.5),Z,rd(s*34.5)),.25);bolt(P(s*34.5,11.72,EZ+.45),rd(s*34.5),.14,gold);bolt(P(s*34.5,11.72,EZ-.45),rd(s*34.5),.14,gold)
 return finish('HT_S012_Goggles',GO,base)
gog=goggles()
def strapat(a0,a1,n,curl=None):
 for z0,z1,r,c in[(-.72,.72,11.26,red),(-.5,-.3,11.3,ivory),(.3,.5,11.3,ivory)]:
  arcs([(11.02,EZ+z0),(r,EZ+z0+.03),(r,EZ+z1-.03),(11.02,EZ+z1)],a0,a1,n,c,max(1,n//6))
start();strapat(33,327,56)
box(P(180,11.3,EZ),(2.3,1.9,.4),gold,.08,(tn(180),Z,rd(180)),.3);box(P(180,11.5,EZ),(1.5,1.1,.12),blue,.02,(tn(180),Z,rd(180)),.2);box(P(180,11.58,EZ),(.24,1.7,.14),steel,.03,(tn(180),Z,rd(180)))
strap=finish('HT_S012_Goggle_Strap',GO,gog)
def eyes(tag,iris_r,pup_r,look,par,kind='iris'):
 out=[]
 for e in EY:
  s,C,n,U,C0=e;start();N=28
  def disc(r,R,m,cx=0,cy=0,k=(1,.7,.35,.02)):
   b=len(vs)
   rows=[[(cx+r*q*cos(tau*i/N),cy+r*q*sin(tau*i/N)) for i in range(N)] for q in k]
   for row in rows:vs.extend([onsph(e,x,y,R) for x,y in row])
   for j in range(len(k)-1):
    for i in range(N):
     q=(i+1)%N;uv=lambda jj,ii:(.5+.5*k[jj]*cos(tau*ii/N),.5+.5*k[jj]*sin(tau*ii/N))
     face([b+j*N+i,b+j*N+q,b+(j+1)*N+q,b+(j+1)*N+i],m,[uv(j,i),uv(j,i+1),uv(j+1,i+1),uv(j+1,i)])
  if kind=='spiral':disc(2.0,RS+.05,spiral)
  else:
   disc(iris_r,RS+.05,iris);disc(pup_r,RS+.09,rub)
   disc(pup_r*.36,RS+.13,ivory,pup_r*.42-.1*s*0,pup_r*.46,(1,.5,.02));disc(pup_r*.17,RS+.13,ivory,-pup_r*.45,-pup_r*.42,(1,.5,.02))
  nm='Left' if s<0 else 'Right'
  o=finish(f'HT_{tag}_Eye_{nm}',C0,par);yaw=-s*10+look[0];o.rotation_euler=(radians(look[1]),0,radians(yaw));o['Pivot']='Eyeball centre. Local Z looks left/right, local X looks up/down. Keep within 18 deg'
  out.append(o)
 return out
def lidpart(e,f,up,m,R=RS+.17,n=22):
 s,C,ny,U,C0=e;rr=ER+.02;b=len(vs);k=5
 for i in range(n+1):
  x=-rr+2*rr*i/n;x*=.999;y1=sqrt(rr*rr-x*x)*(1 if up else -1);y0=f(x*s);y0=min(y0,y1) if up else max(y0,y1)
  for j in range(k+1):vs.append(onsph(e,x,y0+(y1-y0)*j/k,R))
 for i in range(n):
  for j in range(k):
   A=b+i*(k+1)+j;B=A+k+1;ids=[A,B,B+1,A+1];t=[(i/n,j/k),((i+1)/n,j/k),((i+1)/n,(j+1)/k),(i/n,(j+1)/k)]
   if not up:ids=ids[::-1];t=t[::-1]
   face(ids,m,t)
 edge=[]
 for i in range(n+1):
  x=(-rr+2*rr*i/n)*.999;y1=sqrt(rr*rr-x*x)*(1 if up else -1);y0=f(x*s);y0=min(y0,y1) if up else max(y0,y1);
  if abs(y1-y0)>.03:edge.append(onsph(e,x,y0,R+.02))
 sweep(edge,.1,blue,6)
def brow(e,h,slope,bend,L=2.25,r=.62):
 s,C,n,U,C0=e;pts=[]
 for i in range(13):
  t=-1+2*i/12;x=t*L;pts.append(C+U*x*s+Z*(h+slope*x+bend*(1-t*t))+n*(.72+.25*(1-t*t)))
 sweep(pts,[r*(.35+.65*sqrt(max(0,1-(abs(-1+2*i/12))**2.6))) for i in range(13)],red,12)
def mood(tag,up,lo,br,par,name='Mood',col=orange):
 # x is positive towards the outside of each eye
 start()
 for e in EY:
  if up:lidpart(e,up,True,col)
  if lo:lidpart(e,lo,False,col)
  if br:brow(e,*br(e[0]))
 return finish(f'HT_{tag}_{name}',GO,par)
def drops(par,tag):
 start()
 for a,z,r in[(-37.5,19.3,.42),(38.5,18.6,.55),(41.5,20.0,.36)]:
  p=P(a,11.85,z);sweep([p+Z*r*2.3,p+Z*r*1.4,p+Z*r*.5,p,p-Z*r*.55,p-Z*r*.9],[.02,r*.38,r*.85,r,r*.75,.05],wjet,12)
 return finish(f'HT_{tag}_Sweat',GO,par)
# proud / worried / panic
eyes('S0',1.62,1.05,(0,6),gog);mood('S0',lambda x:2.06-.1*x*x,lambda x:-1.8-.1*x*x,lambda s:(3.45,.04,1.05),gog)
eyes('S1',1.42,.8,(9,6),gog);mood('S1',lambda x:1.3-.34*x,lambda x:-1.9-.08*x,lambda s:(3.55,-.30,.35),gog);drops(gog,'S1')
eyes('S2',1.05,.42,(-3,3),gog);mood('S2',None,lambda x:-1.62+.16*sin(x*5),lambda s:(4.0,-.42,.4),gog);drops(gog,'S2')
o=mood('S012',lambda x:-.35-.12*x*x*.4,lambda x:-.42-.12*x*x*.4,None,gog,'Blink');BLINK=o;o['Use']='Show for 0.1 s to blink'
