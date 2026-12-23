# The sunken town. Runs inside look.py. Same outside shape as the solid houses, so roofs, eaves and streets drive the same.
for o in list(data.objects):
 if o.name.startswith('Lake house'):o.data.color_attributes['Dye'].data.foreach_set('color',np.tile(np.array([.10,.16,.17,1],'f'),len(o.data.vertices)))   # the plain house stays inside as the solid part
faded=['ffd9a8','b5e0e6','ffb497','d9e8a2','ffe9a2','cfc6f0'];trim=['1c7f8a','e2562f','f2b233','2f6f9a'];signs=iter(['CAFE SOGGY','PLUMBER','DRY CLEANER','BAIT','UMBRELLAS','HOTEL ATLANTIS','SWIM SCHOOL','SUNDRY: WET','TOWELS','POST','FISH','BOATS','SOCKS'])
here_={(h[0],h[1]) for h in plan['houses']};S0=14.6
def soaked(base,z,n,k=1.):
 """A wall colour at world height z: clean above the old water line, a pale ring at it, then algae, darker towards the ground."""
 wl=20.4+.35*(n-.5);c=dye(base)
 if z>wl:return c*(1-.12*max(0,n-.5))
 d_=wl-z
 if d_<.35:return rgb('f3ecd2')*.8+c*.2
 g=hexmix('5fae7c','2c7f74',min(1,d_/5));m=min(.62,.30+.045*d_+.42*(n-.45));return c*(1-m)+g*m
for num,(hx,hy,roof,hue) in enumerate(plan['houses']):
 b=Batch();k=Batch();e=Batch();base=faded[(num*5+hue)%6];tr=trim[(num*3+1)%4];zs=S0-roof;sg=N(50+num,.9)
 for y0 in np.arange(-6,6,.5):                                          # soaked planks, moss along the edges
  i=int((y0+6)*2);mo=max(0,min(1,(abs(y0+.25)-4.3)/1.5+sg(y0*3)-.55));q=hexmix(['c99f6d','b98f63','d6ad7a','a98a68'][(i*7+num)%4],'6fae4a',mo*.8);b.box((0,y0+.25,-.07),(11.96,.46,.2),q,0,.03)
 for i in range(3):                                                     # worn arrows: this way to the next roof
  y=-3+i*2.6
  for f in (-1,1):b.add([V((0,y+1.1,.055)),V((f*2.1,y-.5,.055)),V((f*2.1,y-1.2,.055)),V((0,y+.4,.055))],[(0,1,2,3) if f<0 else (3,2,1,0)],rgb('ff8a3d')*(.8+.2*sg(i)))
 for side in range(4):
  open_=(hx+(0,12,0,-12)[side],hy) not in here_ if side in (1,3) else True;m=Matrix.Rotation(side*pi/2,3,'Z');T=lambda u,o,z:m@V((u,-6-o,z));n0=sg(side*11)
  for i in range(12):                                                   # eave: bleached stripes, a rusty edge, a little wave in the metal
   u,v=-6+i,-5+i;o=1.15;uo,vo=(-7.15 if i==0 else u),(7.15 if i==11 else v);c=(rgb(tr)*.75+rgb('d9d6c4')*.25) if i%2 else rgb('f6eed9');c=c*(1-.18*sg(i*2.3+side))
   b.add([T(u,0,.03),T(v,0,.03),T(vo,o+.03,-.70),T(uo,o+.03,-.70),T(vo,o+.03,-1.05),T(uo,o+.03,-1.05),T(v,-.05,-1.3),T(u,-.05,-1.3)],[(0,3,2,1),(3,5,4,2),(5,7,6,4)],[c,c,c*.93,c*.93,rgb('b5643a'),rgb('b5643a'),c*.45,c*.45])
  if not open_:continue
  zz=np.arange(zs-1.2,-1.,.45);uu=np.linspace(-6,6,13)
  b.rows([[T(u,-.06+.05*(j%2),z) for u in uu] for j,z in enumerate(zz)],[soaked(rgb(base)*(.94+.08*(j%2)),z+roof,sg(u*.9+side*20)) for j,z in enumerate(zz) for u in uu],False)
  for u in (-5.8,5.8):
   for z in np.arange(zs-1,-1.4,1.):b.box(T(u,.05,z+.5),(.42,.42,.98),soaked('fbf3df',z+roof+.5,sg(z+u)),m,.05)
  rows_=[zs+5.9] if zs<-9 else [];rows_+=[zs+2.3]
  for r_,z in enumerate(rows_):                                         # windows: dark glass, frames, crooked shutters, sills with weed
   for u in ((-3.7,0,3.7) if r_==0 and len(rows_)==2 else (-3.9,3.9)):
    if z+1.1>-1.35:continue
    q=sg(u*3+z);w=z+roof;b.box(T(u,.02,z),(2.1,.16,1.9),soaked('fbf3df',w,q),m,.04);b.box(T(u,.1,z),(1.75,.08,1.55),hexmix('23485c','2f7f80',q),m,.02);b.box(T(u,.16,z),(.1,.06,1.55),soaked('fbf3df',w,q),m,.01);b.box(T(u,.16,z),(1.75,.06,.1),soaked('fbf3df',w,q),m,.01);b.box(T(u,.2,z-1.02),(2.5,.42,.2),soaked('d9a066',w,q),m,.04)
    for f in (-1,1):
     if sg(u+f*7+z)<.24:continue                                        # some shutters are lost
     tilt=Matrix.Rotation((sg(u*5+f)-.5)*(.5 if sg(u+f)<.4 else .08),3,'Y');b.box(T(u+f*1.5,.14,z),(.82,.12,1.8),soaked(tr,w,q),m@tilt,.03)
     for j in range(5):b.box(T(u+f*1.5,.22,z-.62+j*.31),(.62,.06,.12),soaked(tr,w-.7,q),m@tilt,.01)
  if side in (0,2):                                                     # door, step, sign
   dz=zs;b.box(T(0,.04,dz+1.75),(2.5,.2,3.7),soaked('fbf3df',dz+roof+1.7,n0),m,.05)
   for j in range(4):b.box(T(-.78+j*.52,.16,dz+1.62),(.5,.1,3.3),soaked(tr,dz+roof+1.6,sg(j*9)),m,.02)
   b.box(T(0,.22,dz+2.7),(.9,.06,.7),'2c5468',m,.02);b.ball(T(.72,.3,dz+1.6),.11,'ffc93a',6,4);b.box(T(0,.6,dz+.02),(2.9,1.2,.34),soaked('b9c4c2',dz+roof,.5),m,.07)
   if (num*2+side//2)%3!=1:
    t=next(signs,None)
    if t:
     L=len(t)*.62+.9;sz=-1.95 if roof<22 else zs+4.35;tl=Matrix.Rotation(.05*(1 if num%2 else -1),3,'Y');b.box(T(0,.62,sz),(L,.18,1.15),rgb('24404f'),m@tl,.06);b.box(T(0,.70,sz),(L-.24,.1,.93),rgb('fff1d0') if num%2 else rgb(tr),m@tl,.04);words(b,t,lambda u,w:T(u,.77,sz+w-.32+(-.05 if num%2 else .05)*u),.64,'24404f' if num%2 else 'fff6e0',1.1)
     for f in (-1,1):b.pole(T(f*(L/2-.4),.6,sz+.5),T(f*(L/2-.4),.1,sz+1.1),.05,'8f4527',n=5)
  for i in range(16):                                                   # mussels in clusters, always below the old water line
   u=rng.uniform(-5.7,5.7);z=min(rng.uniform(zs,zs+4.5),20.-roof)
   for j in range(rng.randint(3,7)):k.ball(T(u+rng.gauss(0,.28),.04,z+rng.gauss(0,.24)),(.13,.1,.19),rng.choice(['33456b','425a86','2a3a58','e9dfc4']),5,3)
  for i in range(5):                                                    # starfish and pink anemones
   u=rng.uniform(-5.4,5.4);z=min(rng.uniform(zs+.8,zs+6.),19.6-roof);c=rng.choice(['ff7a4a','ff5a8a','ffb13a','f58ac0']);r0=rng.uniform(.22,.42);t0=rng.uniform(0,tau);k.add([T(u,.16,z)]+[T(u+r0*(1 if j%2 else .42)*cos(t0+tau*j/10),.09,z+r0*(1 if j%2 else .42)*sin(t0+tau*j/10)) for j in range(10)],[(0,1+j,1+(j+1)%10) for j in range(10)],c)
  for i in range(9):                                                    # weed that hangs from the eaves and sills
   u=rng.uniform(-6.4,6.4);l=rng.uniform(.6,2.4) if roof>22 else rng.uniform(.4,1.3);w=rng.uniform(.12,.3);c=rng.choice(['7f9a2f','a4a83a','4f8a3c','8a4a3a']);e.rows([[T(u-w*(1-t*.7)+.12*sin(t*5+i),1.05,-1.-l*t),T(u+w*(1-t*.7)+.12*sin(t*5+i),1.05,-1.-l*t)] for t in np.linspace(0,1,6)],c,True)
 for q,t in ((b,'walls'),(k,'mussels'),(e,'weed')):look('Drowned house %02d • %s'%(num+1,t),q,enamel if t!='weed' else cloth,wood_ if t=='walls' else deco,(hx,hy,roof))
# ---- the streets: puddles, crooked lamps, and what the water left behind
b=Batch();p=Batch('up');l=Batch()
def puddle(x,y,rx,ry,lift=.05):
 edge=[ht(x+rx*cos(tau*i/12),y+ry*sin(tau*i/12)) for i in range(12)];z=min(edge)
 if z<ht(x,y)-.02 or max(edge)-ht(x,y)>1.2:return
 q=[V((x+rx*cos(tau*i/22)*(1+.16*sin(3*tau*i/22+x)),y+ry*sin(tau*i/22)*(1+.13*sin(2*tau*i/22+y)),max(ht(x,y),min(z,ht(x,y)+.35))+min(lift,.04))) for i in range(22)];p.add(q,[tuple(range(22))],hexmix('7fd8d0','4fa9b8',rng.random()))
for y in (110,134):
 for i in range(8):
  x_=-66+i*9.6+rng.uniform(-3,3);puddle(x_,y+(6 if x_>-16 else 0)+rng.uniform(-3,3),rng.uniform(1.2,3.1),rng.uniform(.7,1.6))
for i,(x,y) in enumerate([(-66,104.9),(-39,117.5),(-17.6,120.5),(-39,139),(-17.6,141),(-54,128.9),(2,110.9),(-2,134.9)]):
 z=ht(x,y);tl=V((rng.uniform(-.5,.5),rng.uniform(-.35,.35),4.6));a0=V((x,y,z));b.pole(a0,a0+V((0,0,.5)),.28,soaked('24404f',z,.5));b.pole(a0,a0+tl,.12,soaked('24404f',z+2,.5));b.ball(a0+tl+V((0,0,.1)),(.36,.36,.2),'24404f',8,4);l.ball(a0+tl-V((0,0,.18)),.27,'ffd98a',8,5)
def boat(b,x,y,ang,c,roll=.25,L=4.6):
 m=Matrix.Rotation(ang,3,'Z')@Matrix.Rotation(roll,3,'X');o=V((x,y,ht(x,y)+.45));sec=[(-.5,.62),(-.3,.86),(0,.95),(.28,.72),(.5,.05)]
 def ring_(t,w,sc,dz=0):return [o+m@V((t*L,w*sc*sx,sz+dz+.35*(t+.05)**2*2)) for sx,sz in ((-1,.55),(-.8,.05),(-.35,-.32),(.35,-.32),(.8,.05),(1,.55))]
 b.rows([ring_(t,w,1) for t,w in sec],c,False);b.rows([ring_(t,w,.88,.05)[::-1] for t,w in sec],'c99f6d',False);b.rows([[o+m@V((-.5*L,.62*sx,sz+.14)) for sx,sz in ((-1,.55),(-.8,.05),(-.35,-.32),(.35,-.32),(.8,.05),(1,.55))]]*1+[[o+m@V((-.5*L-.02,.62*sx,.69)) for sx in (-1,-.8,-.35,.35,.8,1)]],c,False)
 for t in (-.25,.12):b.box(o+m@V((t*L,0,.32)),(.34,1.7,.1),'fff1d0',m,.02)
boat(b,-19.5,107,1.35,'e2562f',.45);boat(b,-73,112.5,1.2,'2f8fb0',-.2)
o=V((-37.8,133.5,ht(-37.8,133.5)))                                      # somebody's bathtub, duck still in it
b.rows([[o+V((1.15*f*cos(tau*i/16),.62*f*sin(tau*i/16),z)) for i in range(16)] for f,z in ((.7,.18),(.92,.5),(1,1.),(1.08,1.05),(.94,1.02),(.8,.5))],'fff8ea',True,True)
p.add([o+V((.88*cos(tau*i/16),.5*sin(tau*i/16),.82)) for i in range(16)],[tuple(range(16))],'7fd8d0');b.ball(o+V((.25,0,.95)),(.24,.18,.17),'ffcf2e',8,5);b.ball(o+V((.4,0,1.2)),.14,'ffcf2e',8,5);b.box(o+V((.56,0,1.18)),(.12,.12,.05),'ff7a2f',0,.02)
for x,y,c in ((-58.5,104.9,'e2562f'),(-57.3,105.1,'2f8fb0'),(-16.8,136,'f2b233'),(4.5,121,'e2562f'),(5.6,120.8,'f2b233')):
 z=ht(x,y);b.pole((x,y,z),(x,y,z+1.25),.46,soaked(c,z+1,.5),n=12)
 for q in (.2,.65,1.05):b.pole((x,y,z+q-.05),(x,y,z+q+.05),.49,'8f4527',n=12)
# ---- the square: a fountain where the fish stayed, because it's the last water in town
fx,fy=plan['square'];fz=plan['street'];O=lambda x,y,z:V((fx+x,fy+y,fz+z));f=Batch();g=Batch('up')
prof=[(8.2,.0),(7.5,.12),(6.8,.27),(5.8,.65),(5.,1.05),(4.3,1.25),(3.78,1.2),(3.52,.74)]
for i in range(32):
 for j,((r,z),(q,h_)) in enumerate(zip(prof,prof[1:])):
  a0,a1=tau*(i+.03)/32,tau*(i+.97)/32;c=[rgb('b9c9cc'),rgb('7fb8b4'),rgb('dfe6dc'),rgb('ff8a3d') if i%2 else rgb('fff1d8'),rgb('dfe6dc'),rgb('b9c9cc'),rgb('4f9f9a')][j];g.add([O(r*cos(a0),r*sin(a0),z),O(r*cos(a1),r*sin(a1),z),O(q*cos(a1),q*sin(a1),h_),O(q*cos(a0),q*sin(a0),h_)],[(0,1,2,3)],c*(.9+.14*tone(i*3.1+j)))
g.add([O(3.7*cos(tau*i/28),3.7*sin(tau*i/28),1.0) for i in range(28)],[tuple(range(28))],'5fe0cf')
f.pole(O(0,0,.6),O(0,0,2.5),.62,'b9c9cc',.42,12);f.rows([[O(r*cos(tau*i/18),r*sin(tau*i/18),z) for i in range(18)] for r,z in ((.4,2.4),(1.5,2.75),(1.75,3.05),(1.6,3.08),(1.35,2.9),(0.02,2.8))],'c9d6d6',True,True)
def fish(b,o,ang,L,c,belly='fff1d8',up=0.,back='ff7a2f'):
 """A fat round fish, nose at +X."""
 m=Matrix.Rotation(ang,3,'Z')@Matrix.Rotation(-up,3,'Y');sec=[(.5,.03),(.44,.13),(.3,.23),(.08,.28),(-.14,.22),(-.32,.10),(-.42,.05)];b.rows([[o+m@(V((x,r*.62*cos(tau*i/12),r*sin(tau*i/12)))*L) for i in range(12)] for x,r in sec],[hexmix(belly,c,.5+.5*sin(tau*i/12)) for x,r in sec for i in range(12)],True,True,True)
 for s1 in (-1,1):b.add([o+m@(V(p)*L) for p in ((-.40,0,0),(-.68,0,s1*.24),(-.58,0,s1*.02))],[(0,1,2)],back);b.ball(o+m@(V((.34,s1*.115,.07))*L),.055*L,'ffffff',8,5);b.ball(o+m@(V((.365,s1*.145,.07))*L),.03*L,'22303d',6,4)
 b.add([o+m@(V(p)*L) for p in ((.12,0,.26),(-.16,0,.21),(-.12,0,.42))],[(0,1,2)],back)
fish(f,O(0,0,4.1),.6,3.,'ff8a3d',up=1.05,back='e2562f')                 # the statue, spitting
for i in range(5):
 a=tau*i/5+.3;f.rows([[O((.2+1.1*t)*cos(a)+w*.05*sin(a),(.2+1.1*t)*sin(a)-w*.05*cos(a),5.3+1.0*t-2.9*t*t) for w in (-1,1)] for t in np.linspace(0,1.25,8)],'d9fff6',True)
for i,(c,k) in enumerate((('ff8a3d','e2562f'),('ffd35a','f2a226'),('ff6f9a','d9436f'),('5fc3e0','2f8fb0'),('ff8a3d','fff1d8'),('ffd35a','ff7a2f'),('b48ae0','7f5ab8'))):a=tau*i/7;r_=2.55+.3*(i%2);fish(f,O(r_*cos(a),r_*sin(a),1.02+.12*(i%3)),a+pi/2+.2,.95,c,back=k,up=.35 if i%3==0 else 0)
look('Town fountain • steps',g,concrete,deco);look('Town fountain • fish',f,enamel,deco)
# benches with a view of the king's wave, and cobbles in rings
for x,y,a in ((-9.5,9,.0),(9.,10.5,0.),(-10,-6,pi/2)):
 m=Matrix.Rotation(a,3,'Z');o=O(x,y,0);o.z=ht(o.x,o.y)
 for k in range(3):b.box(o+m@V((0,-.3+k*.3,.55)),(2.4,.24,.09),soaked('d9a066',fz+.5,.5),m,.02);b.box(o+m@V((0,-.62,.8+k*.2)),(2.4,.08,.16),soaked('d9a066',fz+.8,.5),m,.02)
 for k in (-1,1):b.box(o+m@V((k,-.1,.25)),(.14,.9,.5),'31566b',m,.02)
co=Batch('up')
for j,r in enumerate(np.arange(8.6,13.4,.8)):
 n=int(r*5.2)
 for i in range(n):
  a0,a1=tau*(i+.06)/n,tau*(i+.94)/n;q=[V((fx+r_*cos(a_),fy+r_*sin(a_),0)) for r_,a_ in ((r,a0),(r,a1),(r+.72,a1),(r+.72,a0))]
  if any(not(-39.4<p_.x<-16.6) for p_ in q):continue
  for p_ in q:p_.z=ht(p_.x,p_.y)+.05
  co.add(q,[(0,1,2,3)],hexmix('8fa6a8','c9cfc0',rng.random()) if j%3 else hexmix('e0a35a','c98a52',rng.random()))
look('Town square • cobbles',co,concrete,deco)
# ---- the boat in the roof. Its deck is the ramp
bx,by,bz=plan['roofboat'];q=Batch();O=lambda x,y,z:V((bx+x,by+y,bz+z));pf=[(-5.6,.0),(-4.2,.12),(-2.6,.5),(-.8,1.02),(1.2,1.64),(3.2,2.22),(4.4,2.5),(5.,2.5)];wd=lambda x:2.5 if x<2 else 2.5-.22*(x-2);zz_=lambda x:float(np.interp(x,[p_[0] for p_ in pf],[p_[1] for p_ in pf]))
for i in range(18):
 x0=-5.2+i*.565;x1=x0+.53
 if x1<5.02:q.add([O(x0,-wd(x0),zz_(x0)+.05),O(x1,-wd(x1),zz_(x1)+.05),O(x1,wd(x1),zz_(x1)+.05),O(x0,wd(x0),zz_(x0)+.05)],[(0,1,2,3)],hexmix('d9b078','a98a68',rng.random()))
for s1 in (-1,1):
 for l_,(k0,k1,c) in enumerate(((0,.22,'fff1d8'),(.22,.62,'2f8fb0'),(.62,1.02,'e2562f'))):q.rows([[O(x,s1*(wd(x)+zz_(x)*1.05*k+.05),max(-.02,zz_(x)*(1-k)+.03)) for x in np.linspace(-5,5,12)] for k in (k0,k1)],c,False)
 words(q,'UNSINKABLE' if s1<0 else 'OOPS',lambda u,w:O(-s1*u*.9+1.2,s1*(wd(1.2-s1*u*.9)+zz_(1.2-s1*u*.9)*(.62-w*.42)*1.05+.12),zz_(1.2-s1*u*.9)*(.38+w*.42)+.08),.8 if s1>0 else .55,'fff6e0',1.2)
for i in range(26):                                                    # broken planks round the hole
 a=rng.uniform(0,tau);x,y=5.3*cos(a)*.95,3.9*sin(a);q.box(O(max(-5.6,min(5.6,x)),y,.16),(rng.uniform(.7,1.6),.26,.09),rng.choice(['c99f6d','b98f63','8a6a4a']),Matrix.Rotation(rng.uniform(0,tau),3,'Z')@Matrix.Rotation(rng.uniform(-.5,.5),3,'Y'),.02)
look('Roof boat • painted',q,enamel,deco)
# ---- washing lines over the streets. Nobody took the washing in, and the weed joined it
lines=Batch();wash=Batch()
for i,(x0,y0,z0,x1,y1,z1) in enumerate(((-62,104.2,23.1,-61,115.8,21.5),(-53,104.2,23.1,-54.5,115.8,21.4),(-64,128.2,21.3,-65,139.8,19.6),(-50,128.2,21.3,-52,139.8,19.6),(-6,110.2,23.1,-7,121.8,21.4),(3,110.2,23.1,2,121.8,21.4),(-3,134.2,21.3,-4,145.8,19.6),(-39.8,120,21.2,-16.2,126,21.2),(-39.8,143,19.4,-12.2,148.5,19.4))):
 A0,A1=V((x0,y0,z0)),V((x1,y1,z1));L=(A1-A0).length;at=lambda t:A0.lerp(A1,t)-V((0,0,.30*L/6*4*t*(1-t)));d_=(A1-A0).normalized();n_=16
 for k in range(n_):lines.pole(at(k/n_),at((k+1)/n_),.035,'fff1d8',n=5)
 t=.09
 while t<.92:
  w=rng.uniform(.5,1.);p0,p1=at(t),at(min(.97,t+w/L));kind=rng.choice(['shirt','towel','trunks','weed','weed','sock','fish']);c=rng.choice(['ff7a2f','2fa8b0','ffd35a','fff1d8','e2562f','ff8ab0']);D=V((0,0,-1));mid=(p0+p1)/2;e_=(p1-p0)*.5
  sw=V((-d_.y,d_.x,0))*rng.uniform(-.16,.16)
  if kind=='towel':wash.rows([[p0+D*h_*1.5+sw*h_,p1+D*h_*1.5+sw*h_] for h_ in np.linspace(0,1,7)],[rgb(c if j%2 else 'fff6e0') for j in range(7) for _ in (0,1)],False)
  elif kind=='shirt':wash.add([mid+e_*a_+D*b_+sw*b_ for a_,b_ in ((-.6,0),(.6,0),(1.25,.45),(.9,.7),(.62,.5),(.62,1.3),(-.62,1.3),(-.62,.5),(-.9,.7),(-1.25,.45))],[(0,1,4,7),(1,2,3,4),(0,7,8,9),(7,4,5,6)],c)
  elif kind=='trunks':wash.add([mid+e_*a_+D*b_+sw*b_ for a_,b_ in ((-.7,0),(.7,0),(.85,.85),(.12,.85),(0,.4),(-.12,.85),(-.85,.85))],[(0,4,5,6),(0,1,4),(1,2,3,4)],c)
  elif kind=='sock':wash.add([mid+e_*a_+D*b_ for a_,b_ in ((-.3,0),(.2,0),(.2,.6),(.8,.75),(.75,1.),(-.3,.95))],[(0,1,2,5),(2,3,4,5)],c)
  elif kind=='fish':fish(wash,mid+D*.55,rng.uniform(0,tau),.8,c,up=pi/2)
  else:
   for j in range(4):o_=p0.lerp(p1,j/3);l_=rng.uniform(.8,1.9);wash.rows([[o_+d_*(.09*(1-t_)*s1+.1*sin(5*t_+j))+D*l_*t_ for s1 in (-1,1)] for t_ in np.linspace(0,1,6)],rng.choice(['7f9a2f','a4a83a','4f8a3c']),True)
  t+=(w+rng.uniform(.25,.8))/L
look('Washing lines • float',lines,enamel,deco);look('Washing • float weed',wash,cloth,deco)
look('Town street • float things',b,enamel,deco);look('Street puddles • float',p,glossy,deco);look('Street lamps • float',l,lamp,deco)
