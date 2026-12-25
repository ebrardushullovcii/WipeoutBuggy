# ---------- lower storey: plinth, walls, dock posts, waist deck, two mouths
start()
def side(f):
 for s in(1,-1):f(s)
for s in (1,-1):
 a0,a1=(26,154) if s>0 else (-154,-26)
 arcs([(12.0,0),(12.15,.1),(12.15,.62),(12.0,.75),(11.3,.75)],a0,a1,30,blue,5)
 arcs([(11.75,.74),(11.8,.8),(11.8,1.0),(11.7,1.06),(11.3,1.06)],a0,a1,30,steel,5)
 arcs([(11.55,1.05),(11.36,1.7),(11.28,3),(11.28,7.4),(11.5,8.2),(12.2,9.02)],a0,a1,30,aqua,5)
 for z,h,r,c in [(1.95,.34,11.4,ivory),(2.3,.14,11.42,blue),(7.05,.2,11.42,ivory),(7.45,.44,11.5,orange)]:
  arcs([(r-.08,z-h/2),(r,z-h/2+.05),(r,z+h/2-.05),(r-.08,z+h/2)],a0,a1,30,c,5)
# timber posts, same vocabulary as the cannon's dock piles
for a in POST:
 d=rd(a);u=tn(a)
 def tp(z):return d*(12.75-z*.075)+Z*z
 box(d*12.75+Z*.26,(2.0,2.0,.52),blue,.1,(u,-d,Z));box(d*12.75+Z*.6,(1.72,1.72,.24),steel,.06,(u,-d,Z))
 for i in(-1,1):
  for j in(-1,1):bolt(d*(12.75+j*.68)+u*i*.68+Z*.72,Z,.12,blue)
 rod(tp(.5),tp(9.05),.78,wood,12,0,.66)
 for z,r,h,c in [(1.1,.9,.8,deep),(1.56,.89,.14,gold),(2.55,.8,.3,red),(6.9,.75,.36,blue),(8.6,.84,.8,deep)]:
  lat(tp(z-h/2),tp(z+h/2)-tp(z-h/2),[(0,r-.12),(.05,r),(h-.05,r),(h,r-.12)] if h>.2 else [(0,r-.08),(.02,r),(h-.02,r),(h,r-.08)],c,12,False)
  if h>.35:bolt(tp(z)+d*(r-.03),d,.14)
 for z,r in((1.84,.76),(7.28,.7)):lat(tp(z),Z,[(.0,r),(.08,r+.11),(.165,r+.02),(.245,r+.11),(.325,r+.02),(.405,r+.11),(.49,r)],rope,12,False)
 for i in(-1,1):beam(tp(6.7),d*12.0+u*i*2.1+Z*9.0,(.4,.42),wood,.04)
# waist ring and walkway
level(9.2,12.75,.46,blue,.08);level(9.72,13.15,.78,orange,.09);level(10.17,13.25,.22,ivory,.05)
arcs([(13.15,10.26),(13.05,10.36),(11.0,10.36)],0,360,64,deep,16)
for i in range(36):bolt(P(i*10+5,13.12,9.72),rd(i*10+5),.14,blue)
level(10.6,11.3,.5,blue,.08);level(10.93,11.12,.24,gold,.05)
for i in range(32):bolt(P(i*11.25+5,11.28,10.6),rd(i*11.25+5),.11,steel)
# ---- the mouth, built at the front then copied to the back
def archring(inner,outer,y0,y1,m,mi_=None):
 k=len(inner);b=len(vs)
 for y in(y0,y1):
  for q in(outer,inner):vs.extend([V((x,y,z)) for x,z in q])
 for i in range(k-1):
  t=[(0,(i%4)/4),(1,(i%4)/4),(1,(i%4+1)/4),(0,(i%4+1)/4)]
  o0,i0,o1,i1=[b+j*k+i for j in range(4)]
  face([o0,i0,i0+1,o0+1][::-1],m,t,False);face([o0,o0+1,o1+1,o1],m,t)
  # From the driver's seat the worn edges of the navy swatch look like static.
  # Keep the liner on the clean centre of the same enamel, at both doors.
  lining=[(.5+.006*(u-.5),.5+.006*(v-.5)) for u,v in t] if mi_==blue else t
  face([i0,i1,i1+1,i0+1],mi_ or m,lining)
def mouth():
 inn=arch(3.8,6.05,1.7);out=arch(5.6,8.98,2.4)
 archring(inn,out,-12.75,-9.6,orange,blue)
 # pinstripe set into the frame
 a=arch(5.02,8.05,2.3);b=arch(5.2,8.23,2.4);archring(a,b,-12.79,-12.7,ivory)
 lip=[V((x,-12.95,z)) for x,z in arch(4.38,6.62,2.25,8)]
 rr=[.8,.8]+[.78]*(len(lip)-4)+[.8,.8]
 sweep(lip,rr,red,14)
 for s in(-1,1):
  rod((s*4.38,-12.95,0),(s*4.38,-12.95,.7),1.0,blue,16,.12);rod((s*4.38,-12.95,.7),(s*4.38,-12.95,.86),.95,steel,16,.04)
  for z in(1.0,1.2):ring((s*4.38,-12.95,z),Z,.82,.08,ivory,16,6)
  # cheek lamps
  p=V((s*4.95,-13.05,7.75))
  # toothy valance bolts
  for z in(1.4,2.8,4.2):bolt((s*5.32,-12.78,z),-Y,.12,blue)
 # sign and bulbs
 box((0,-12.98,8.12),(6.3,1.42,.5),blue,.09,(X,Z,-Y),.3);sticker((0,-13.235,8.12),-Y,6.1,1.24,garage)
 for i in range(11):
  for z in(7.44,8.8):blob((-2.9+i*.58,-13.27,z),.105,warm)
 # nose: the garage roundel, readable from far away
 p=V((0,-13.6,10.75));rod(p+Y*1.9,p-Y*.1,1.35,deep,28,.05);rod(p+Y*.2,p-Y*.35,1.95,blue,32,.1);ring(p-Y*.3,-Y,1.8,.17,red,28,6);sticker(p-Y*.37,-Y,3.42,3.42,wrench,True,40)
 for i in range(14):t=tau*i/14;blob(p-Y*.46+V((cos(t)*1.8,0,sin(t)*1.8)),.115,warm)
 # flared guide rails: hit them at speed and they steer you in
 for s in(-1,1):
  pts=catmull([(s*5.1,-13.7,.62),(s*5.5,-15.6,.62),(s*6.3,-17.7,.62),(s*7.5,-19.6,.62)],4)
  sweep(pts,.46,red,10,colors=lambda i,j:ivory if (j//2)%2 else red);ball(pts[-1],.46,red,10,5);ball(pts[0],.46,ivory,10,5)
  for q in pts[1::4]:rod((q.x,q.y,0),(q.x,q.y,.5),.24,blue,10)
 # roadside board
 q=V((-9.6,-18.9,0));rod(q,q+Z*4.9,.17,wood,10);rod(q,q+Z*.6,.3,blue,10,.05);rod(q+Z*2.6,q+Z*2.8,.2,red,10)
 n=(-Y-X*.12).normalized();u=Z.cross(n);box(q+Z*4.1-Y*.2,(3.3,1.9,.22),blue,.05,(u,Z,n),.22);sticker(q+Z*4.1-Y*.2+n*.118,n,3.2,1.8,drive);ball(q+Z*5.1,.24,yellow,10,6)
k=mark();mouth();spin(k,0)
k=mark();mouth();spin(k,180)
# ---- wall dressing, every bay gets something to look at
def plate(a,z,w,h,m,r=11.62,tilt=0):
 d=rd(a);u=tn(a);p=d*r+Z*z;box(p-d*.12,(w+.18,h+.18,.36),blue,.07,(u,Z,d),.24);sticker(p+d*.068,d,w,h,m)
def port(a,z,R=.95):
 d=rd(a);p=d*11.3+Z*z;rod(p-d*.1,p+d*.34,R,blue,24,.06);ring(p+d*.34,d,R*.84,R*.13,gold,20,5);rod(p,p+d*.3,R*.74,warm,20);
 box(p+d*.33,(R*1.5,.09,.09),blue,0,(tn(a),Z,d));box(p+d*.33,(.09,R*1.5,.09),blue,0,(tn(a),Z,d));pins(p+d*.36,d,R*.84,8,.06,steel)
def vent(a,z,w=2.2,h=1.1):
 d=rd(a);u=tn(a);box(d*11.36+Z*z,(w,h,.3),blue,.05,(u,Z,d),.16)
 for i in range(4):box(d*11.54+Z*(z+h*(.3-.2*i)),(w*.86,.12,.14),steel,.0,(u,Z,d))
plate(53,4.75,3.9,3.9,badge,11.75);plate(-127,4.75,3.9,3.9,badge,11.75)
port(-46.5,5.4);port(-59.5,5.4);plate(-53,3.4,3.4,1.5,danger)
port(120.5,5.4);port(133.5,5.4);plate(127,3.4,3.2,1.5,clear)
for a in(82,98,-82,-98):vent(a,5.6,1.5)
for a in(90,-90):
 d=rd(a);u=tn(a)
# life rings on two posts
for a in(35,-145):
 d=rd(a);u=tn(a);p=d*13.35+Z*4.6;ring(p,d,.9,.26,red,24,7,lambda i,j:ivory if (i+1)%6<2 else red);rod(p-d*.7,p-d*.1,.2,blue)
 sweep([p+(u*cos(t)+Z*sin(t))*(1.13+.15*abs(sin(t*2))) for t in [tau*j/32 for j in range(24)]],.045,rope,4,True)
# service ladder up to the walkway
def ladder(a,r,z0,z1,w=.42,n=None,top=True):
 d=rd(a);u=tn(a)
 for i in(-1,1):
  p=d*r+u*i*w;rod(p+Z*z0,p+Z*z1,.07,steel,8)
  if top:sweep([p+Z*(z1-.05),p+Z*(z1+.6),p+Z*(z1+1.0)-d*.2,p+Z*(z1+.95)-d*.6,p+Z*(z1+.1)-d*.75],.07,orange,8)
 k=int((z1-z0)/.42)
 for i in range(k):q=d*r+Z*(z0+.3+i*.42);rod(q-u*w,q+u*w,.055,steel if i%5 else orange,6)
ladder(-122,13.55,.3,10.3)
for z in(3,7.4):
 for i in(-1,1):rod(P(-122,13.55,z)+tn(-122)*i*.42,P(-122,11.3,z)+tn(-122)*i*.42,.06,blue,6)
base=finish('HT_S0123_Base')
# ---------- tongues: entry and exit ramps, flush drive-over pads
start()
def tongue(out):
 L=[(-9.0,3.35),(-12,3.4),(-14,3.55),(-16.5,3.9),(-18.6,3.95),(-20.2,3.5),(-21.2,2.55),(-21.7,1.2)]
 q=[(-w,y) for y,w in L]+[(w,y) for y,w in L[::-1]]
 slab(Z*.035,X,Y,Z,q,.07,red,.03,True)
 ins=[(x*.9,y if i in(0,len(q)-1) else y+.33) for i,(x,y) in enumerate(q)]
 b=len(vs)
 for (x,y) in q[1:-1]:vs.append(V((x*.965,y+.12*(y<-17),.074)))
 for (x,y) in q[1:-1]:vs.append(V((x*.9,y+.36*(y<-17),.074)))
 k=len(q)-2
 for i in range(k-1):face([b+i,b+i+1,b+k+i+1,b+k+i],ivory,[(0,.2),(1,.2),(1,.8),(0,.8)],False)
 for i in range(3):
  y=-12.6-i*2.75;c=[V((-2.05,y-1.15,.076)),V((2.05,y-1.15,.076)),V((2.05,y+1.15,.076)),V((-2.05,y+1.15,.076))]
  b=len(vs);vs.extend(c);t=[(0,0),(1,0),(1,1),(0,1)];face(list(range(b,b+4)),chevron,t[2:]+t[:2] if out else t,False)
tongue(False);k=mark();tongue(True);spin(k,180)
tong=finish('HT_S0123_Tongues')
# ---------- walkway railing: sound and wrecked versions
def railing(bad):
 start();N=48;q=random.Random(9)
 def pt(i,z):
  a=i*360/N;w=0;h=0
  if bad:w=.55*sin(i*.9)*(1 if i%9<5 else .2);h=-.35*abs(sin(i*.63))*(1 if i%9<5 else .2)
  return P(a,12.85+w*(z-10.3),z+h*(z-10.3))
 def gap(i):
  i%=N
  return i in(47,0) or i in(23,24) or (bad and i in(5,6,17,29,30,38))
 for i in range(N):
  if gap(i) and gap(i-1):continue
  if i%2==0 or gap(i) or gap(i-1):rod(P(i*360/N,12.85,10.3),pt(i,11.55),.075,blue,6);rod(P(i*360/N,12.85,10.32),P(i*360/N,12.85,10.55),.13,gold,6)
  ball(pt(i,11.55),.115,orange,6,4) if gap(i) or gap(i-1) else None
 run=[]
 for i in range(1,N):
  if not gap(i):run.append(i)
  elif run:
   if len(run)>1:
    for z,r,c in[(11.55,.1,orange),(10.98,.05,steel)]:sweep([pt(j,z) for j in run],r,c,6 if r>.06 else 4)
   run=[]
 return finish('HT_S23_Railing_Bent' if bad else 'HT_S01_Railing',Z*10.36,base)
rail=railing(False);rail2=railing(True)
