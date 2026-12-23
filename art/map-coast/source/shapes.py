"""New pieces for the playground. Runs with Batch, V, Matrix, polar, ring, rope, bunting and the enamel colours in scope.

Every edge a car can reach slopes, so it climbs instead of stopping. Only house walls stand upright.
Unreal draws and collides with the front of a face only. After a change, run source/faces.py: it must find no back faces."""
def back(b,first,only=0):
 """Give thin sheets added since face number `first` a back side of their own."""
 for f in list(b.f[first:]):
  if only and len(f)!=only:continue
  p=[V(b.v[i]) for i in f];n=(p[1]-p[0]).cross(p[2]-p[0]).normalized()*.014;k=len(b.v)
  b.v.extend(q-n for q in p);b.c.extend(b.c[i] for i in f);b.f.append(tuple(range(k,k+len(f)))[::-1]);b.sm.append(False)
def flags(b,*a):n=len(b.f);bunting(b,*a);back(b,n,3)
def quad(b,p,c):b.add([V(q) for q in p],[(0,1,2,3)],c)
def slope_ring(b,top,out,foot,bands,run=1.28):
 """Skirt from an edge down to z=foot. top: points, out: outward directions. It flattens towards the foot."""
 cuts=np.linspace(0,1,len(bands)+1)
 def pt(p,n,k):
  h=p[2]-foot;return V((p[0]+n[0]*h*run*(.86*k+.24*k**4),p[1]+n[1]*h*run*(.86*k+.24*k**4),p[2]-h*k))
 for a,c,col in zip(cuts,cuts[1:],bands):b.rows([[pt(p,n,a) for p,n in zip(top,out)],[pt(p,n,c) for p,n in zip(top,out)]],col,False)
def awning(b,h,hue):
 """Striped slope round a flat roof of half size h."""
 for k in range(4):
  m=Matrix.Rotation(k*pi/2,3,'Z');n=12
  for i in range(n):
   u,v=-h+2*h*i/n,-h+2*h*(i+1)/n;o=h+1.15
   uo,vo=(-o if i==0 else u),(o if i==n-1 else v);c=milk if i%2 else hue
   b.add([m@V(p) for p in [(u,-h,-.01),(v,-h,-.01),(vo,-o,-.74),(uo,-o,-.74),(vo,-o,-1.0),(uo,-o,-1.0),(v,-h+.3,-1.2),(u,-h+.3,-1.2)]],[(0,3,2,1),(3,5,4,2),(5,7,6,4)],c)
def house(name,hue,second):
 """12 x 12 m, wall to wall with its neighbours. Origin in the middle of the roof."""
 b=Batch();h=6.;w=5.72
 b.box((0,0,-4.),(2*w-.1,2*w-.1,7.4),hue,bev=.02)
 for k in range(24):b.box((k*.5-5.75,0,-.13),(.49,12,.26),rgb(timbers[(k*7)%5])*(.93+.05*(k%3)),bev=.02)
 for j,(u,c) in enumerate([(-1.1,hue),(0,milk),(1.1,second)]):quad(b,[(u-.45,-4.9,.012),(u+.45,-4.9,.012),(u+.45,4.9,.012),(u-.45,4.9,.012)],c)
 for k in range(4):
  m=Matrix.Rotation(k*pi/2,3,'Z')
  for i in range(12):
   u=-h+i;quad(b,[m@V(p) for p in [(u,-h,.014),(u+1,-h,.014),(u+1,-h+.42,.014),(u,-h+.42,.014)]],coral if i%2 else milk)
  for j in range(11):b.box(m@V((0,-w,-1.75-j*.52)),(2*w,.1,.49),rgb(hue)*(.86+.09*((j*3+k)%3)),m,.03)
  for u in (-1,1):b.box(m@V((u*5.79,-5.79,-4.35)),(.43,.43,6.2),milk,m,.01)
  for u in (-3.75,3.75):
   b.box(m@V((u,-w-.05,-2.75)),(2.3,.16,1.7),milk,m);b.box(m@V((u,-w-.12,-2.75)),(1.96,.1,1.36),navy,m)
   b.box(m@V((u,-w-.17,-2.75)),(.1,.06,1.36),milk,m);b.box(m@V((u,-w-.17,-2.75)),(1.96,.06,.1),milk,m)
   b.box(m@V((u,-w-.14,-3.72)),(2.5,.3,.2),second,m)
  b.box(m@V((0,-w-.05,-4.4)),(3.0,.18,4.7),milk,m);b.box(m@V((0,-w-.12,-4.5)),(2.6,.12,4.5),second,m)
  for u in (-.66,.66):b.box(m@V((u,-w-.19,-2.95)),(.8,.05,.8),navy,m)
  b.box(m@V((0,-w-.2,-4.6)),(.1,.06,4.3),milk,m)
 awning(b,h,hue);b.save(name,paint)
for i,(hue,second) in enumerate([(coral,aqua),(aqua,butter),(butter,coral)]):house('Town house %d'%i,hue,second)
# ---- Launch hump on a roof's north edge, 1.3 m high, for both ways. Northbound it throws you onto the next row.
# Its back is a striped sunshade that reaches 4.5 m out over the street at 14 degrees, so a car coming from the north lands on it softly.
# Origin in the middle of the 12 m deep roof.
def wedge(w,k=1.,name=''):
 b=Batch();h=w/2;c=3.6;shade=.24
 prof=[(c-7.2,-.02)]+[(c+y,z*k) for y,z in ((-5.7,.07),(-4.2,.24),(-2.7,.52),(-1.3,.88),(0,1.32),(.7,1.32),(1.5,1.15),(2.4,.92))]+[(7.2,.47*k),(8.9,.05),(10.5,-.35)]
 roof=lambda y:-.02 if y<=6 else -.02-(y-6)*.63
 for i in range(w):
  u,v=-h+i,-h+i+1;col=(coral if (i//2)%2 else milk) if w>9 else (coral if i%2 else milk)
  b.rows([[V((u,y,z+.012)),V((v,y,z+.012))] for y,z in prof],col,False)
  for (y0,z0),(y1,z1) in zip(prof[-3:],prof[-2:]):quad(b,[(v,y0,z0-shade),(u,y0,z0-shade),(u,y1,z1-shade),(v,y1,z1-shade)],col)   # seen from the street
  y,z=prof[-3];quad(b,[(u,y,z-shade),(v,y,z-shade),(v,y,roof(y)),(u,y,roof(y))],col)                               # closes the hollow under it
  y,z=prof[-1];quad(b,[(u,y,z+.012),(v,y,z+.012),(v,y,z-shade),(u,y,z-shade)],butter)
 for s in (-1,1):
  def side(q):b.add([V(p) for p in (q if s>0 else q[::-1])],[(0,1,2,3)],butter)
  for (y0,z0),(y1,z1) in zip(prof,prof[1:]):
   if y1>7.3:side([(s*h,y0,z0+.012),(s*h,y0,z0-shade),(s*h,y1,z1-shade),(s*h,y1,z1+.012)]);continue
   e0,e1=(h+2.2*max(0,z-roof(y))+.02 for y,z in ((y0,z0),(y1,z1)));side([(s*h,y0,z0+.012),(s*e0,y0,roof(y0)),(s*e1,y1,roof(y1)),(s*h,y1,z1+.012)])
  y,z=prof[-3];e=h+2.2*(z-roof(y))+.02;q=[(s*h,y,z),(s*e,y,roof(y)),(s*h,y,roof(y))];b.add([V(p) for p in (q if s>0 else q[::-1])],[(0,1,2)],butter)   # closes the end over the awning
 for i in range(w//6+1):                              # slanted props from the house wall to the shade
  x=-h+.6+(w-1.2)*i/(w//6);p,q=V((x,5.8,-2.6)),V((x,9.4,-.33));d=q-p;m=Matrix.Rotation(atan2(d.z,d.y),3,'X');b.box((p+q)/2,(.22,d.length,.22),milk,m,.02)
 b.save('Roof wedge %d'%w+name,paint)
wedge(18);wedge(8);wedge(18,.8,' low')
# ---- Plank bridge over an 8 m alley, level with the roofs. X runs across, the south edge lines up with the houses.
b=Batch()
for i in range(18):b.box((-4.25+i*.5,-2.2,-.14),(.49,7.2,.3),rgb(timbers[(i*3)%5])*(.93+.05*(i%3)),bev=.02)
for s,y in ((-1,-5.8),(1,1.4)):
 for i in range(9):quad(b,[(-4.5+i,y-.25,.018),(-3.5+i,y-.25,.018),(-3.5+i,y+.2 if s<0 else y+.0,.018),(-4.5+i,y+.2 if s<0 else y+.0,.018)],coral if i%2 else milk)
 b.box((0,y-s*.6,-.42),(9.,.3,.3),'753922',bev=.02)
b.save('Roof bridge',wood)
# ---- Beach-ball kicker: a round ramp, 24 m across, that throws you up whichever way you come
b=Batch();prof=[(13.5,-.75),(12,-.02),(10.9,.2),(9.8,.5),(8.7,.88),(7.6,1.33),(6.5,1.84),(5.6,2.28)];seg=48
hues=[coral,milk,aqua,milk,butter,milk]
for w0 in range(12):
 a=[tau*(w0*4+i)/seg for i in range(5)]
 b.rows([[V((r*cos(t),r*sin(t),z)) for t in a] for r,z in prof],hues[w0%6],True)
b.rows([[V((r*cos(tau*i/seg),r*sin(tau*i/seg),z)) for i in range(seg)] for r,z in [(5.6,2.28),(4.3,2.28)]],navy,False,True)
b.rows([[V((r*cos(tau*i/seg),r*sin(tau*i/seg),2.28)) for i in range(seg)] for r in (4.3,.05)],butter,False,True)
b.save('Beach-ball kicker',paint)
# ---- The bridge
y0,y1=DECK;ym=(y0+y1)/2;b=Batch()
def kerb(b,x0,x1,edge,s,z,n):
 """Low rounded edge, 0.26 m high. s is the outward side."""
 prof=[(.95,.012),(.62,.16),(.36,.25),(.12,.25),(-.95,-.62),(-.95,-.8),(.3,-1.5),(.95,-1.5)]
 for u,e in ((x0,1),(x1,-1)):b.add([V((u,edge-s*d,z+k)) for d,k in (prof if s*e>0 else prof[::-1])],[tuple(range(len(prof)))],navy)
 for i in range(n):
  a=x0+(x1-x0)*i/n;c=x0+(x1-x0)*(i+1)/n
  b.rows([[V((u,edge-s*d,z+k)) for u in ((a,c) if s>0 else (c,a))] for d,k in [(.95,.012),(.62,.16),(.36,.25),(.12,.25),(-.95,-.62),(-.95,-.8),(.3,-1.5)]],coral if i%2 else milk,False)
for i in range(60):
 a=i*.5-13.25;b.box((a,ym,11.9),(.492,y1-y0,.28),rgb(timbers[(i*3)%5])*(.92+.06*(i%3)),bev=.02)
 for u in (-3.2,3.2):b.pole((a,ym+u,12.03),(a,ym+u,12.05),.05,iron,n=6)
for s,e in ((-1,y0),(1,y1)):
 kerb(b,-13.5,16.5,e,s,12.04,30);b.box((1.5,e-s*.6,11.35),(30,.5,.86),'753922')
for v in (ym-3.4,ym,ym+3.4):b.box((1.5,v,11.4),(30,.42,.75),'753922')
for a in (-7.5,10.5):
 b.box((a,ym,10.8),(.6,y1-y0-.6,.5),'964831')
 for s in (-1,1):
  v=ym+s*5.1;b.pole((a,v,-1),(a,v,10.7),.46,'89442c',.34,12)
  for k in (-1,1):b.pole((a,v,6.9),(a+k*4.2,v,11.1),.24,'af6434')
  for h in (1.04,1.21,1.38,6.71,6.85,10.2):b.pole((a,v,h),(a,v,h+.14),.5 if h<2 else .43,hemp)
b.save('The stitch • causeway',wood)
b=Batch()
for a in (-13.42,16.4):
 for v in (y0-1.2,y1+1.2):
  p=V((a,v,11.2));b.pole(p,p+Z*8.4,.15,navy,.08);b.ball(p+Z*8.43,.19,butter)
  for h in (2.4,2.7,6.6):b.pole(p+Z*h,p+Z*(h+.18),.16,coral)
 flags(b,(a,y0-1.2,19.5),(a,y1+1.2,19.5),1.0,18)
b.save('Regatta pennants',paint)
# ---- Race pier: planks on a causeway of sand
b=Batch()
for k in range(94):
 u=192+.58*k;b.box((u,146,2.82),(.573,19.2,.4),rgb(timbers[(k*3)%5])*(.92+.06*(k%3)),bev=.02)
for s in (-1,1):kerb(b,191.7,246.2,146+s*9.6,s,3.02,46)
for k in range(3):
 for i in range(26):b.box((193.5+k*.61,146+(i-12.5)*.61,3.035),(.61,.61,.02),navy if (i+k)%2 else milk,bev=.002)
b.save('Salt Rush • departure pier',wood)
# ---- Landing ship. +Y points up the beach. In over the bow, across the deck, off the stern.
prof=[(18.4,-.45),(16.6,.02),(14.5,.42),(12,.94),(9.5,1.44),(7,1.92),(5,2.22),(3,2.38),(0,2.4),(-3,2.4),(-6,2.4),(-8,2.52),(-10,2.86),(-12,3.42),(-14,4.17),(-16,5.05),(-16.6,5.25)]
py,pz=np.array(prof)[::-1].T
def deck(v):return float(np.interp(v,py,pz))
def rail(v):return 1.05*float(np.interp(v,[-15.5,-9,-5,4,11],[0,.7,1,1,0]))      # the sides curl up like a wave
cross=[(0,0),(2.4,0),(4.6,.0),(5.6,.09),(6.5,.3),(7.3,.62),(8,1.)];cross=[(-u,k) for u,k in cross[:0:-1]]+cross
b=Batch();ys=np.r_[np.arange(18.4,-16.6,-.7),-16.6]
def row(v):return [V((u,v,deck(v)+k*rail(v))) for u,k in cross]
for i,(a,c) in enumerate(zip(ys,ys[1:])):b.rows([row(c),row(a)],rgb(timbers[(i*3)%5])*(.93+.05*(i%3)),False)
for j in range(5):       # chevrons to the stern
 v=9.-j*4.6
 for s in (-1,1):
  q=[(0,v-1.5),(0,v-.6),(s*2.6,v+1.),(s*2.6,v+.1)];q=q[::-1] if s>0 else q;quad(b,[(u,w,deck(w)+.02) for u,w in q],butter)
for s in (-1,1):         # painted edge
 for i in range(24):
  a,c=17-i*1.4,17-(i+1)*1.4;f=lambda v,k:(s*(7.3+.7*k),v,deck(v)+(.62+.38*k)*rail(v)+.015);q=[f(a,0),f(a,1),f(c,1),f(c,0)];quad(b,q if s<0 else q[::-1],coral if i%2 else milk)
top=[];out=[]
for v in ys:top.append((8,v,deck(v)+rail(v)));out.append((1,0))
for t in np.linspace(0,1,7)[1:]:top.append((8,-16.6,5.25));out.append((cos(-t*pi/2),sin(-t*pi/2)))
half=len(top)
top+=[(-p[0],p[1],p[2]) for p in top[::-1]];out+=[(-p[0],p[1]) for p in out[::-1]]
slope_ring(b,top,out,-1.1,[butter,coral,milk,aqua,navy,navy]);b.save('Reef runner • landing ship',paint)
# Everything tall on the ship stands outside the deck and is only there to look at.
b=Batch()
for s in (-1,1):
 p=V((s*10.8,-2,0));q=V((s*12.4,-2,17.6));b.pole(p,q,.32,'884428',.16,12);b.ball(q,.34,butter)
 for k in (.3,.34,.6):m=p.lerp(q,k);b.pole(m,p.lerp(q,k+.02),.36,coral if k!=.34 else milk,n=12)
 flags(b,q,(s*8.8,-16.4,6.2),1.2,11);flags(b,q,(s*9.4,14.5,5.6),1.2,11)
 rows=[];                                                                 # curled prow, shaped like a surfboard
 for t in np.linspace(0,1,9):
  w=.95*sin(pi*(.12+.82*t))**.7;c=V((s*(9.7+.9*sin(t*2.2)),13.8+2.4*t-3.2*t*t,-.5+6.8*t));rows.append([c+V((s*.16,-w,0)),c+V((s*.3,0,0)),c+V((s*.16,w,0)),c+V((-s*.16,w,0)),c+V((-s*.3,0,0)),c+V((-s*.16,-w,0))])
 if s<0:rows=[r[::-1] for r in rows]
 for i in range(8):b.rows(rows[i:i+2],[navy,navy,coral,milk,aqua,aqua,milk,butter][i],True,True,i in(0,7))
for j,c in enumerate([coral,milk,aqua,aqua,milk,coral,coral,milk,butter]):   # the sail hangs high between the masts
 rows=[]
 for t in np.linspace(j/9,(j+1)/9,3):rows.append([V((w*(11.75+.45*t),-2+1.9*sin(pi*t)*(1-.4*w*w),10.6+t*6.4+1.0*(w*w-1)*(1-t))) for w in np.linspace(-1,1,17)])
 n=len(b.f);b.rows(rows,c);back(b,n)
b.save('Reef runner • sail and pennants',paint)
