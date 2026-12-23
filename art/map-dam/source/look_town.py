# The sunken town. Runs inside look.py. Same outside shape as the solid houses, so roofs, eaves and streets drive the same.
for o in list(data.objects):
 if o.name.startswith('Lake house'):o.hide_render=True
faded=['ffd9a8','b5e0e6','ffb497','d9e8a2','ffe9a2','cfc6f0'];trim=['1c7f8a','e2562f','f2b233','2f6f9a'];signs=iter(['PLUMBER','DRY CLEANER','BAIT','UMBRELLAS','HOTEL ATLANTIS','SWIM SCHOOL','CAFE SOGGY','TOWELS','POST','FISH','BOATS','SOCKS'])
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
  i=int((y0+6)*2);mo=max(0,min(1,(abs(y0+.25)-4.3)/1.5+sg(y0*3)-.55));q=hexmix(['c99f6d','b98f63','d6ad7a','a98a68'][(i*7+num)%4],'6fae4a',mo*.8);b.box((0,y0+.25,-.10),(11.96,.46,.2),q,0,.03)
 for i in range(3):                                                     # worn arrows: this way to the next roof
  y=-3+i*2.6
  for f in (-1,1):b.add([V((0,y+1.1,.018)),V((f*2.1,y-.5,.018)),V((f*2.1,y-1.2,.018)),V((0,y+.4,.018))],[(0,1,2,3) if f<0 else (3,2,1,0)],rgb('ff8a3d')*(.8+.2*sg(i)))
 for side in range(4):
  open_=(hx+(0,12,0,-12)[side],hy) not in here_ if side in (1,3) else True;m=Matrix.Rotation(side*pi/2,3,'Z');T=lambda u,o,z:m@V((u,-6-o,z));n0=sg(side*11)
  for i in range(12):                                                   # eave: bleached stripes, a rusty edge, a little wave in the metal
   u,v=-6+i,-5+i;o=1.15;uo,vo=(-7.15 if i==0 else u),(7.15 if i==11 else v);c=(rgb(tr)*.75+rgb('d9d6c4')*.25) if i%2 else rgb('f6eed9');c=c*(1-.18*sg(i*2.3+side))
   b.add([T(u,0,-.01),T(v,0,-.01),T(vo,o,-.74),T(uo,o,-.74),T(vo,o,-1.),T(uo,o,-1.),T(v,-.3,-1.2),T(u,-.3,-1.2)],[(0,3,2,1),(3,5,4,2),(5,7,6,4)],[c,c,c*.93,c*.93,rgb('b5643a'),rgb('b5643a'),c*.45,c*.45])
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
b=Batch();p=Batch();l=Batch()
def puddle(x,y,rx,ry,lift=.05):
 edge=[ht(x+rx*cos(tau*i/12),y+ry*sin(tau*i/12)) for i in range(12)];z=min(edge)
 if z<ht(x,y)-.02 or max(edge)-ht(x,y)>1.2:return
 q=[V((x+rx*cos(tau*i/22)*(1+.16*sin(3*tau*i/22+x)),y+ry*sin(tau*i/22)*(1+.13*sin(2*tau*i/22+y)),max(ht(x,y),min(z,ht(x,y)+.35))+min(lift,.04))) for i in range(22)];p.add(q,[tuple(range(22))],hexmix('7fd8d0','4fa9b8',rng.random()))
for y in (110,134):
 for i in range(8):puddle(-66+i*9.6+rng.uniform(-3,3),y+rng.uniform(-3,3),rng.uniform(1.2,3.1),rng.uniform(.7,1.6))
for i,(x,y) in enumerate([(-66,104.9),(-30,104.9),(2,104.9),(-54,128.9),(-10,128.9),(-44,115.1),(-6,139.1)]):
 z=ht(x,y);tl=V((rng.uniform(-.5,.5),(.9 if y<106 or 128<y<130 else -.9)*.35,4.6));a0=V((x,y,z));b.pole(a0,a0+V((0,0,.5)),.28,soaked('24404f',z,.5));b.pole(a0,a0+tl,.12,soaked('24404f',z+2,.5));b.ball(a0+tl+V((0,0,.1)),(.36,.36,.2),'24404f',8,4);l.ball(a0+tl-V((0,0,.18)),.27,'ffd98a',8,5)
def boat(b,x,y,ang,c,roll=.25,L=4.6):
 m=Matrix.Rotation(ang,3,'Z')@Matrix.Rotation(roll,3,'X');o=V((x,y,ht(x,y)+.45));sec=[(-.5,.62),(-.3,.86),(0,.95),(.28,.72),(.5,.05)]
 def ring_(t,w,sc,dz=0):return [o+m@V((t*L,w*sc*sx,sz+dz+.35*(t+.05)**2*2)) for sx,sz in ((-1,.55),(-.8,.05),(-.35,-.32),(.35,-.32),(.8,.05),(1,.55))]
 b.rows([ring_(t,w,1) for t,w in sec],c,False);b.rows([ring_(t,w,.88,.05)[::-1] for t,w in sec],'c99f6d',False);b.rows([[o+m@V((-.5*L,.62*sx,sz+.14)) for sx,sz in ((-1,.55),(-.8,.05),(-.35,-.32),(.35,-.32),(.8,.05),(1,.55))]]*1+[[o+m@V((-.5*L-.02,.62*sx,.69)) for sx in (-1,-.8,-.35,.35,.8,1)]],c,False)
 for t in (-.25,.12):b.box(o+m@V((t*L,0,.32)),(.34,1.7,.1),'fff1d0',m,.02)
boat(b,-22,105.6,.15,'e2562f',.45);boat(b,-73,112.5,1.2,'2f8fb0',-.2)
o=V((-37.5,129.4,ht(-37.5,129.4)))                                      # somebody's bathtub, duck still in it
b.rows([[o+V((1.15*f*cos(tau*i/16),.62*f*sin(tau*i/16),z)) for i in range(16)] for f,z in ((.7,.18),(.92,.5),(1,1.),(1.08,1.05),(.94,1.02),(.8,.5))],'fff8ea',True,True)
p.add([o+V((.88*cos(tau*i/16),.5*sin(tau*i/16),.82)) for i in range(16)],[tuple(range(16))],'7fd8d0');b.ball(o+V((.25,0,.95)),(.24,.18,.17),'ffcf2e',8,5);b.ball(o+V((.4,0,1.2)),.14,'ffcf2e',8,5);b.box(o+V((.56,0,1.18)),(.12,.12,.05),'ff7a2f',0,.02)
for x,y,c in ((-58.5,104.7,'e2562f'),(-57.3,104.9,'2f8fb0'),(-17,129.2,'f2b233'),(4.5,115,'e2562f')):
 z=ht(x,y);b.pole((x,y,z),(x,y,z+1.25),.46,soaked(c,z+1,.5),n=12)
 for q in (.2,.65,1.05):b.pole((x,y,z+q-.05),(x,y,z+q+.05),.49,'8f4527',n=12)
look('Town street • float things',b,enamel,deco);look('Street puddles • float',p,glossy,deco);look('Street lamps • float',l,lamp,deco)
