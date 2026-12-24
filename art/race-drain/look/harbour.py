"""The harbour between the last river and the ship: containers, a crane, the pier's lamps and things that wait for a ship."""
from drain_kit import *
COLS=[CORAL,TEAL,YELLOW,'d9d3c0',STEEL,ORANGE,'7fa650'];D1=R.cutlen(1);T1=degrees(float(R.line(R.cuts[1][0])[2]))
LINES=['BATHTUBS','DUCKS, ASSORTED','LEFT SHOES','THIS SIDE DOWN','NOT PIRATES','SAND FOR BEACH','WATER, DEHYDRATED','SPARE ANCHORS','FRAGILE. WAS','MORE CONTAINERS','LOST UMBRELLAS','RETURN TO SENDER']
def stacks():
 """Where the solid containers of the plain race stand, read from its own mesh: middle, size, in the shortcut's direction."""
 with bpy.data.libraries.load(os.path.join(RACE,'race-drain.blend')) as (a,b):b.meshes=['Containers']
 me=b.meshes[0];P=np.array([v.co[:] for v in me.vertices]).reshape(-1,24,3);bpy.data.meshes.remove(me);A=np.array(rot('Z',T1).to_3x3());out=[]
 for q in P:l=q@A;out.append((V(((q.min(0)+q.max(0))/2).tolist()),(l.max(0)-l.min(0))))
 return out
STACKS=stacks()
@piece('Containers • ribs')
def ribs():
 """A coat of paint and ribs around every row of solid boxes. What a wheel can reach is not a finger thicker than before."""
 b=Batch(501);tx=Batch(502);r=Random(6);rows={}
 for c,d in STACKS:rows.setdefault((round(c.x*sin(radians(T1))*-1+c.y*cos(radians(T1)),0),),[]).append((c,d))
 lanes_=sorted(rows)
 for k,key in enumerate(lanes_):
  for n,(c,d) in enumerate(rows[key]):
   M=Matrix.Translation(c)@rot('Z',T1);l,w,h=d;m=max(1,int(round(h/2.6)));outer=k in (0,len(lanes_)-1)
   for j in range(m):
    col=r.choice(COLS);hh=h/m;z=-h/2+hh*(j+.5);wn,lo=worn(col,.12,.5,.12),worn(dark(col,.22),.2,.5,.1)
    for s in ((-1,) if k==0 else (1,) if k==len(lanes_)-1 else ()):
     F=M@face((0,s*w/2,z),(-s,0,0) if s>0 else (1,0,0),Z);nr=18
     for i in range(nr):
      x0=-l/2+l*i/nr;e=l/nr;b.add([F@V((x0+e*a,y,o)) for y in (-hh/2+.12,hh/2-.12) for a,o in ((0,.015),(.25,.015),(.4,.085),(.85,.085),(1,.015))],[[q,q+1,6+q,5+q] for q in range(4)],[wn,lo,light(col,.08),lo],False,None,.015)
     for y in (-hh/2+.06,hh/2-.06):b.add([F@V((x,y+v,.1)) for x,v in ((-l/2,-.06),(l/2,-.06),(l/2,.06),(-l/2,.06))],[[0,1,2,3]],lo,False,None,.02)
     for x in (-l/2+.08,l/2-.08):b.add([F@V((x+u,y,.1)) for u,y in ((-.08,-hh/2),(.08,-hh/2),(.08,hh/2),(-.08,hh/2))],[[0,1,2,3]],lo,False,None,.02)
     if (n+j)%2==0 and hh>1.7:t=LINES[(n*3+j*5+k)%len(LINES)];words(tx,flat(F),t,9.6,min(1.15,hh*.44),'fff6e2' if col not in (YELLOW,'d9d3c0') else NAVY,0,0,.12,tol=.02)
    for s in (-1,1):                                                    # doors at the ends of a row
     F=M@face((s*l/2,0,z),(0,s,0),Z);quad(b,F,-w/2,w/2,-hh/2,hh/2,.02,lo);[quad(b,F,x-w*.225,x+w*.225,-hh/2+.14,hh/2-.14,.035,wn) for x in (-w*.24,w*.24)];[b.tube([F@V((x,-hh/2+.1,.07)),F@V((x,hh/2-.1,.07))],.035,4,'dfe6e4',None,True,False) for x in (-w*.34,-w*.12,w*.12,w*.34)]
 return {'enamel':b,'paint':tx}
def pile(boxes,seed):
 def f():
  b,tx=Batch(510+seed),Batch(520+seed);r=Random(seed)
  for k,(x,y,z,t) in enumerate(boxes):
   col=COLS[(k*2+seed)%len(COLS)];M=at(x,y,1.3+2.62*z)@rot('Z',t);corrugated(b,M,12.,2.5,2.6,col)
   for s in (-1,1):words(tx,flat(M@face((0,s*1.3,0),(-s,0,0),Z)),LINES[(k*5+seed+(s>0)*3)%len(LINES)],9.4,1.05,'fff6e2' if col not in (YELLOW,'d9d3c0') else NAVY,0,0,.03,tol=.02)
  return {'enamel':b,'paint':tx}
 return f
def quay(a,side,clear,turn=0.):return spot(a,side,clear,turn)
piece('Harbour • pile 1',frames=[quay(1565,1,12,82),quay(1700,-1,11,97)])(pile([(0,0,0,0),(.4,2.8,0,1),(-.3,1.4,1,4),(0,-2.9,0,-2),(1.2,-2.6,1,-9),(.6,.2,2,11)],1))
piece('Harbour • pile 2',frames=[quay(1645,-1,12,90),quay(1805,-1,10,70)])(pile([(0,0,0,0),(-.6,2.9,0,-3),(0,1.3,1,-5)],3))
@piece('Harbour • crane',frames=[quay(1730,-1,24,72)])
def crane():
 """A harbour crane, 38 m high. It has lifted something it shouldn't have."""
 b,r,lamp=Batch(531),Batch(532),Batch(533);O,D=worn(ORANGE,.15,.4,.12),worn(NAVY,.1,.5,.14)
 for x in (-7,7):
  for y in (-5,5):r.box((x,y,.0),(2.6,1.6,1.4),D,None,.08);b.box((x*.93,y*.93,9.),(1.0,1.0,17.),O,None,.06);[r.lathe([(.55,-.5),(.6,0),(.55,.5)],14,NIGHT,at(x+e,y,-.5)@rot('X',90),False) for e in (-.8,.8)]
  b.tube([(x*.98,-4.8,2.5),(x*.92,4.6,16)],.28,7,O);b.tube([(x*.98,4.8,2.5),(x*.92,-4.6,16)],.28,7,O)
 for y in (-4.6,4.6):b.box((0,y,17.4),(15.,1.2,1.4),O,None,.06)
 for x in (-6.5,6.5):b.box((x,0,17.4),(1.2,10,1.4),O,None,.06)
 r.lathe([(3.2,18.),(3.4,18.6),(3.2,19.4)],24,NIGHT,None,False);C=at(0,0,19.4)@rot('Z',-28)
 b.box((0,3.,2.6),(5.6,8.4,5.),worn('fff1d8',.12,.5,.1),C,.12);b.box((0,3.,5.35),(6.,8.8,.5),D,C,.08);b.box((2.0,-2.6,2.6),(2.4,3.,3.4),worn(CORAL,.05,.6,.1),C,.1);quad(lamp,C@face((2.0,-4.13,2.9),X,Z),-.9,.9,-.7,.9,.02,'bfe9f2');quad(lamp,C@face((3.22,-2.6,2.9),(0,1,0),Z),-1.1,1.1,-.7,.9,.02,'bfe9f2')
 for s in (-1,1):words(b,flat(C@face((s*2.85,3.2,2.7),(0,s,0),Z)),'OOPS LTD.',7.2,1.7,NAVY,0,0,.05,tol=.015)
 tip=V((0,-27,19.));root=V((0,-1.6,3.));n=9                                  # the boom, a lattice
 for sx,sz in ((-1,0),(1,0),(0,1.7)):b.tube([C@(root+V((sx*1.3,0,sz))),C@(tip+V((sx*.4,0,sz*.4)))],.2,6,O)
 L3=lambda t,i:C@(root.lerp(tip,t)+V(((-1.3,1.3,0)[i]*(1-t*.7),0,(0,0,1.7)[i]*(1-t*.6))))
 for k in range(n):
  for i,j in ((0,1),(1,2),(2,0)):b.tube([L3(k/n,i),L3((k+1)/n,j)],.09,4,(CREAM,ORANGE)[k%2],None,True,False)
 mast=C@V((0,3.2,11.5));b.tube([C@V((-2,1.5,5.4)),mast],.22,6,O);b.tube([C@V((2,1.5,5.4)),mast],.22,6,O);b.tube([C@V((0,6.6,5.4)),mast],.2,6,O)
 for t in (.55,1.):r.tube([mast,L3(t,2)],.06,4,NIGHT)
 T=C@tip;b.lathe([(.7,-.25),(.5,0),(.7,.25)],16,D,C@Matrix.Translation(tip)@rot('Y',90),False);h=T-Z*21;[r.tube([T+X*e,h+X*e],.05,4,NIGHT) for e in (-.3,.3)];lamp.egg(T+Z*.9,(.35,.35,.35),8,5,'ff5a3c')
 H=Matrix.Translation(h)@rot('Z',30);r.box((0,0,0),(.9,.5,1.),YELLOW,H,.08);r.tube([H@V((0,0,-.5)),H@V((0,0,-1.2)),H@V((.45,0,-1.7)),H@V((0,0,-2.2)),H@V((-.5,0,-1.8))],.16,7,'c3ced2')
 LEVEL[0]=1;K=H@at(0,0,-6.9);duck(b,K@Matrix.Scale(2.1,4),0,CORAL,False,38,34);b.torus(2.1,.5,24,8,[CORAL,'fff6e2']*4,K@at(0,.1,1.1));[r.tube([H@V((0,0,-2.1)),K@V((x*1.9,y*1.9,1.4))],.045,4,NIGHT) for x,y in ((1,.2),(-1,.2),(0,-1),(0,1.1))];LEVEL[0]=0
 return {'enamel':b,'rusty':r,'lamp':lamp}
def lamps():
 F=[]
 for a in np.arange(1512,1960,44):
  for s in (-1,1):
   if any(abs(a-j)<30 for j in R.J):continue
   M=spot(a,s,3.2,-90*s)
   if beside(*M.translation.xy)[0]<20 and M.translation.z>3:F.append(M)
 return F
@piece('Harbour • lamp',frames=lamps())
def lamp_():
 """A pier lamp with a life ring, and a seagull that lives there."""
 b,lamp=Batch(541),Batch(542);b.lathe([(.55,-.6),(.55,.35),(.34,.5),(.2,.8),(.15,4.),(.13,6.6)],10,[NAVY,NAVY,GOLD,NAVY,NAVY],None,False,(False,True));b.tube([(0,0,6.5),(0,-.3,7.1),(0,-1.0,7.35),(0,-1.7,7.1)],.11,7,NAVY)
 b.lathe([(.12,.45),(.5,.12),(.62,-.02)],14,[NAVY,GOLD],at(0,-1.75,6.75),False);lamp.egg((0,-1.75,6.72),(.34,.34,.24),10,5,'ffe2a0');b.torus(.5,.14,18,6,[CORAL,'fff6e2']*3,at(0,-.22,2.6)@rot('X',90))
 G=at(0,0,6.75);b.egg((0,.02,.26),(.2,.36,.2),9,5,'f7f7f2',G);b.egg((0,-.3,.5),(.13,.14,.13),8,5,'f7f7f2',G);b.egg((0,-.5,.47),(.05,.14,.045),6,4,ORANGE,G)
 for s in (-1,1):b.egg((s*.17,.1,.3),(.06,.36,.12),7,4,'9fb0b8',G);b.egg((s*.09,-.39,.54),(.03,.03,.035),5,3,NIGHT,G)
 return {'enamel':b,'lamp':lamp}
@piece('Harbour • bollards',frames=[spot(a,s,1.6,0) for a in range(1520,1950,31) for s in (-1,1) if not any(-22<a-j<24 for j in R.J) and float(spot(a,s,1.6).translation.z)>5])
def bollard():
 b=Batch(551);[b.lathe([(.42,-.4),(.36,.1),(.3,.55),(.52,.72),(.5,.92),(.2,1.02)],12,[YELLOW,NIGHT,YELLOW,YELLOW,light(YELLOW,.2)],at(0,y,0),True,(False,True)) for y in (-.9,.9)]
 b.tube([(0,-.9,.45),(.1,-.4,.28),(0,0,.2),(-.1,.4,.28),(0,.9,.45)],.1,6,CREAM);return {'enamel':b}
@piece('Harbour • luggage',frames=[spot(a,s,c,-90*s) for a,s,c in ((1532,-1,4),(1622,1,4.5),(1762,1,4.5),(1890,-1,4.5),(1925,1,4))])
def luggage():
 """Suitcases that have been waiting since the last ship, the one before it and the one that sank."""
 b,br=Batch(561),Batch(562)
 for x,y,z,w,h,d,c,t in ((-1.6,0,.75,1.8,1.4,.7,CORAL,6),(-1.4,.1,1.75,1.5,.6,.9,TEAL,-9),(.5,.1,1.05,1.3,2.0,.8,YELLOW,3),(2.1,-.2,.6,1.7,1.15,.7,NAVY,-14),(2.0,-.1,1.55,1.2,.75,.65,'d9d3c0',12)):
  M=at(x,y,z)@rot('Z',t);b.box((0,0,0),(w,d,h),worn(c,.0,.8,.1),M,.1)
  for e in (-.3,.3):b.box((e*w,0,0),(.14,d+.05,h+.05),dark(c,.35),M,.02)
  br.tube([M@V((-.2,0,h/2)),M@V((-.2,0,h/2+.18)),M@V((.2,0,h/2+.18)),M@V((.2,0,h/2))],.045,5,GOLD);[br.box((e*w/2.05,f*d/2.05,g*h/2.05),(.18,.16,.18),GOLD,M,.02) for e in (-1,1) for f in (-1,1) for g in (-1,1)]
 LEVEL[0]=1;duck(b,at(.5,.1,2.05)@rot('Z',-10)@Matrix.Scale(.55,4),4,NAVY,False,0,0);LEVEL[0]=0;return {'enamel':b,'brass':br}
