"""The mining town that calls itself a harbour. Houses keep the layout's outer shape: 12 x 12 m, origin in the middle of the roof,
a sloping eave all round. Everything on the roofs is paint, so a car never catches on it."""
from brush import *
SEA='2a9fb0';SEA2='56c6c4';DEEP='1c6f92';FOAM='fff0cf';CLAY=['e9a06c','f3c894','d97f5c'];TRIM=['2a9fb0','d8553a','2a9fb0'];NIGHT='1d3350';TILE=['c9583a','dd7046','b84c36'];WOOD=['a8663f','bd7a4a','95573a']
def ring(b,p,r,t,M,cols=('fff0cf','e0553c')):
 """Lifebuoy: a fat ring, red and cream."""
 n=16;m=6;P=[((r+t*cos(tau*j/m))*cos(tau*i/n),(r+t*cos(tau*j/m))*sin(tau*i/n),t*sin(tau*j/m)) for i in range(n) for j in range(m)]
 F=[];C=[]
 for i in range(n):
  for j in range(m):F.append([i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m]);C.append(cols[(i//2)%2])
 b.add(P,F,C,True,M@at(*p))
def house(k,foot):
 """k: colour, foot: where the street meets the wall, measured down from the roof."""
 b=Batch(k+3);h=6.;clay=CLAY[k];trim=TRIM[k];r=Random(k)
 tide=foot+1.9                                                        # painted sea: the same height above the street everywhere
 for side in range(4):
  M=rot('Z',90*side);W=lambda *q:[(x,y,z) for x,y,z in q]
  def wall(p):t=min(max((p.z-foot)/6.,0),1);return mix(mix(clay,'8f4a45',.34),mix(clay,'ffe3b4',.16),t**.7)
  cols=[-h+i for i in range(13)];lv=[-9.5,foot,foot+1.2,foot+3,-1.1]
  b.add([(x,-h,z) for z in lv for x in cols],[[q*13+i,q*13+i+1,(q+1)*13+i+1,(q+1)*13+i] for q in range(4) for i in range(12)],wall,True,M,0.)
  # waves painted round the foot of every house
  xs=[-h+.4*i for i in range(31)];top=lambda x,o=0.:tide+.34*sin(x*tau/4+o)+.1*sin(x*tau/2)
  b.ribbon([(x,-h-.025,-9.5) for x in xs],[(x,-h-.025,top(x)) for x in xs],lambda p:mix(DEEP,SEA,min(max((p.z-foot)/2,0),1)),M)
  b.ribbon([(x,-h-.04,top(x)-.17) for x in xs],[(x,-h-.04,top(x)+.05) for x in xs],FOAM,M)
  b.ribbon([(x,-h-.04,top(x,2.)-.95) for x in xs],[(x,-h-.04,top(x,2.)-.82) for x in xs],SEA2,M)
  # door with a round top, two portholes in lifebuoys
  a=[(1.25*cos(t),-h-.1,foot+2.35+1.05*sin(t)) for t in np.linspace(0,pi,9)];d=[(1.25,-h-.1,foot-1.5)]+a+[(-1.25,-h-.1,foot-1.5)]
  o=[(1.58*cos(t),-h-.06,foot+2.35+1.38*sin(t)) for t in np.linspace(0,pi,9)];o=[(1.58,-h-.06,foot-1.5)]+o+[(-1.58,-h-.06,foot-1.5)]
  b.add(o,[list(range(len(o)))],'fbe2b0',False,M);b.add(d,[list(range(len(d)))],trim,False,M)
  for x in (-.62,.62):b.box((x,-h-.13,foot+1.),(.95,.08,1.5),mix(trim,'10283c',.25),M,.03)
  b.lathe([(.0,.0),(.13,.03),(.1,.14),(.0,.16)],8,'ffc83d',M@at(.95,-h-.1,foot+1.75)@rot('X',90))
  for x in (-3.85,3.85):
   Q=M@at(x,-h-.05,foot+2.95)@rot('X',90);n=18
   b.add([(.95*cos(tau*i/n),.95*sin(tau*i/n),0) for i in range(n)],[list(range(n))],lambda p:mix(NIGHT,'3f6f8f',min(max(p.y+.4,0),1)),False,Q)
   b.box((0,0,.03),(1.8,.12,.08),'fbe2b0',Q,.02);b.box((0,0,.03),(.12,1.8,.08),'fbe2b0',Q,.02);ring(b,(0,0,.05),1.02,.17,Q)
  for i in range(6):b.lathe([(.17,0),(.17,.62),(.1,.66)],7,WOOD[i%3],M@at(-5+2*i,-h+.05,-1.62)@rot('X',90),True)
  # a rain pipe, very clean, never used
  x=5.45;b.tube([(x,-h-.25,-1.05),(x,-h-.25,foot+.8),(x-.12,-h-.42,foot+.5),(x-.4,-h-.75,foot+.42)],.13,7,mix('6fb7b2','ffffff',.1),M)
  for z in (-2.2,foot+1.6):b.box((x,-h-.18,z),(.42,.3,.12),'c89a3c',M,.02)
  # clay tiles on the sloping eave
  n=16;o=h+1.15
  for i in range(n):
   u,v=-h+2*h*i/n,-h+2*h*(i+1)/n;s0=o/h;m=(u+v)/2;c=TILE[(i*5+side)%3];lo=lambda q:q*s0
   b.add([(u,-h,0),(m,-h,.0),(v,-h,0),(lo(u),-o,-.76),(lo(m),-o,-.62),(lo(v),-o,-.76),(lo(u),-o,-.96),(lo(m),-o,-.96),(lo(v),-o,-.96)],[[3,4,1,0],[4,5,2,1],[6,7,4,3],[7,8,5,4]],[mix(c,'ffd79c',.16),c,mix(c,'5b2233',.45),mix(c,'5b2233',.45)],False,M)
  b.add([(-h,-h,-1.2),(h,-h,-1.2),(o,-o,-.96),(-o,-o,-.96)],[[3,2,1,0][::-1]],mix(WOOD[0],'5b2233',.3),False,M)
 roof=lambda p:mix('f0b682','d98a5c',.5+.5*sin(p.x*.9+p.y*.5))
 g=np.linspace(-h,h,7);b.add([(x,y,0) for y in g for x in g],[[j*7+i,j*7+i+1,j*7+i+8,j*7+i+7] for j in range(6) for i in range(6)],roof,False)
 R=lambda x0,x1,y0,y1,z,c:b.add([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[[0,1,2,3]],c,False,None,.0)
 if k<2:                                                              # a swimming pool, as far as paint can take you
  R(-4.9,4.9,-4.3,4.3,.012,FOAM);n=14
  for i in range(n):
   u,v=-4.4+8.8*i/n,-4.4+8.8*(i+1)/n;R(u,v,-3.8,3.8,.02,mix(SEA2,DEEP if k==0 else SEA,i/(n-1)))
  for y in (-1.27,1.27):
   for i in range(8):R(-4.2+1.1*i,-3.6+1.1*i,y-.09,y+.09,.028,'e0553c' if i%2 else FOAM)
  for q in range(5):
   xs=np.linspace(-3.9+q*1.7,-2.4+q*1.7,9);y0=r.uniform(-3.2,3.);b.ribbon([(x,y0+.22*sin((x+q)*4.2)-.06,.03) for x in xs],[(x,y0+.22*sin((x+q)*4.2)+.06,.03) for x in xs],'b8ecdd')
  b.text('DEPTH: 0.0 m' if k==0 else 'NO SPLASHING',.62,'1d3350',at(0,-4.62,.03) if k==0 else at(0,4.62,.03),.0)
 else:                                                                # sunbathing towels
  for x,c,d in ((-3.2,'e0553c',FOAM),(0,SEA,FOAM),(3.2,'ffc14d','e0553c')):
   for i in range(9):R(x-1.05,x+1.05,-3.6+.8*i,-2.8+.8*i,.02,c if i%2 else d)
 return b
def wave(w=18):
 """The launch hump, painted as a breaking wave. The same shape as the layout's roof wedge, so it drives the same."""
 b=Batch(5);h=w/2;c=3.6;shade=.24;roof=lambda y:-.02 if y<=6 else -.02-(y-6)*.63
 prof=[(c-7.2,-.02),(c-5.7,.07),(c-4.2,.24),(c-2.7,.52),(c-1.3,.88),(c-.62,1.10),(c,1.32),(c+.7,1.32),(c+1.5,1.15),(6.,.92),(7.2,.47),(8.9,.05),(10.5,-.35)]
 tone=[DEEP,mix(DEEP,SEA,.5),SEA,SEA,SEA2,SEA2,FOAM,FOAM,SEA2,SEA,SEA,mix(DEEP,SEA,.5)];n=w
 for i in range(n):
  u,v=-h+w*i/n,-h+w*(i+1)/n;m=(u+v)/2
  for q,((a,p),(d,z)) in enumerate(zip(prof,prof[1:])):
   if q in (4,8):                                                     # foam runs down in points
    up=q==4;t=FOAM;o=tone[q];b.add([(u,a,p),(m,a,p),(v,a,p),(v,d,z),(m,d,z),(u,d,z)],[[0,1,5],[1,4,5],[1,2,3],[1,3,4]] if up else [[0,1,5],[1,4,5],[1,3,4],[1,2,3]],[o,t,o,t] if up else [t,o,o,t],False)
   else:b.add([(u,a,p),(v,a,p),(v,d,z),(u,d,z)],[[0,1,2,3]],tone[q],False)
  for (a,p),(d,z) in zip(prof[-3:],prof[-2:]):b.add([(v,a,p-shade),(u,a,p-shade),(u,d,z-shade),(v,d,z-shade)],[[0,1,2,3]],FOAM if i%2 else SEA)
  a,p=prof[-3];b.add([(u,a,p-shade),(v,a,p-shade),(v,a,roof(a)),(u,a,roof(a))],[[0,1,2,3]],SEA);a,p=prof[-1];b.add([(u,a,p),(v,a,p),(v,a,p-shade),(u,a,p-shade)],[[0,1,2,3]],FOAM)
 for k in (-1,1):
  side=lambda f,col=SEA:b.add(f if k>0 else f[::-1],[list(range(len(f)))],col)
  for (a,p),(d,z) in zip(prof,prof[1:]):
   if d>7.3:side([(k*h,a,p),(k*h,a,p-shade),(k*h,d,z-shade),(k*h,d,z)])
   else:side([(k*h,a,p),(k*(h+2.2*(p-roof(a))+.02),a,roof(a)),(k*(h+2.2*(z-roof(d))+.02),d,roof(d)),(k*h,d,z)],mix(SEA,DEEP,.35))
  a,p=prof[-3];side([(k*h,a,p),(k*(h+2.2*(p-roof(a))+.02),a,roof(a)),(k*h,a,roof(a))])
 for i in range(4):x=-h+.8+(w-1.6)*i/3;b.tube([(x,5.8,-2.5),(x,9.4,-.36)],.12,6,WOOD[1])
 return b
def bridge():
 """Planks over an 8 m alley, level with the roofs."""
 b=Batch(6)
 for i in range(18):b.box((-4.25+.5*i,0,-.13),(.49,11.8,.26),WOOD[(i*5)%3],None,.03)
 for y in (-5.2,0,5.2):b.box((0,y,-.38),(9.2,.32,.24),mix(WOOD[2],'5b2233',.3),None,.03)
 return b
def make(clay,paint,wood):
 out={}
 for k in range(3):
  for t,f in (('',-5.6),(' tall',-7.4)):q='Mining house %d%s'%(k,t);out[q]=house(k,f).save(q,clay)
 out['Roof wedge']=wave().save('Roof wedge',paint);out['Roof bridge']=bridge().save('Roof bridge',wood);return out
