"""Rescue: the back, the roof and the legs. Runs inside build.py after patrol.py."""
# 1 first aid kit: a suitcase as big as a van, strapped behind the chair
C=V((0,4.55,9.35));box(C,(7.3,1.75,3.25),cream,.22,radius=.45);box(C,(7.42,.30,3.36),steel,.06,radius=.45)
for x in(-2.4,2.4):box(C+V((x,0,0)),(.42,1.86,3.40),red,.05)
pipe(catmull([C+V((-.8,0,1.55)),C+V((-.7,0,2.15)),C+V((.7,0,2.15)),C+V((.8,0,1.55))],3),.15,navy,8)
for d in(F,Y):sticker(C+d*.90,d,2.1,2.1,emblem,True)
for s in(1,-1):sticker(C+X*s*3.68,X*s,1.55,1.55,emblem,True);box(C+V((s*3.0,-.93,-.1)),(.5,.14,.5),gold,.03)
for s in(1,-1):timber_((s*2.2,2.95,DECK_Z+.3),(s*2.2,4.6,7.72),(.26,.26))
q=C+V((3.05,-.1,2.55));rod(q-Y*.62,q+Y*.62,1.02,plaster,24,.04);rod(q-Y*.66,q+Y*.66,.40,cream,16);rod(q-Y*.70,q+Y*.70,.28,mouth,12);rows=[[q+V((1.02+.06*k,y,.0-.42*k+.10*sin(k*1.4))) for y in(-.60,.60)] for k in range(7)];strip(rows,plaster,lambda j,i:(i,j/6));strip([r[::-1] for r in rows],plaster,lambda j,i:(i,j/6))
done('R1_Kit',C,'LP_Base')
# 2 taxi sign on the roof, and a bus stop at the back corner
T0=V((0,1.75,17.35))
def taxisign(name,p,parent):
 box(p-Z*.88,(2.6,.8,.22),navy,.05);box(p,(3.9,.95,1.62),taxi if False else yellow,.12,radius=.2)
 for d in(F,Y):sticker(p+d*.49,d,3.7,1.48,taxi)
 for x in(-1.0,1.0):rod(p+V((x,0,-1.35)),p+V((x,0,-.8)),.10,steel,8)
 done(name,p,parent)
taxisign('R2_TaxiSign',T0,'LP_Roof')
BS=V((-4.75,2.45,0));rod(BS+V((0,1.45,0)),BS+V((0,1.45,4.6)),.10,navy,9);p=BS+V((0,1.45,4.35))
for d in(-X,X,):sticker(p+d*.08,d,1.55,1.55,bus)
box(p,(.12,1.62,1.62),navy,.03);box(BS+Z*.62,(.85,2.5,.16),timber,.03)
for y in(-1.0,1.0):box(BS+V((0,y,.28)),(.7,.18,.56),red,.03)
posed('guard',BS+V((.0,-.62,.70)),-90,pose_={'head':(0,0,34),'chest':(-5,0,0),'upperarm.L':(-14,-10,0),'upperarm.R':(-14,10,0)});posed('guard',BS+V((.0,.52,.70)),-90,pose_={'head':(-8,0,-24),'chest':(-5,0,0),'upperarm.R':(-150,24,0),'upperarm.L':(-14,-10,0)})
done('R2_BusStop',BS,'LP_Base')
# 3 pit stop: the legs become an ambulance station you drive through
for s in(1,-1):
 X0=s*3.42;box((X0,0,2.72),(1.22,7.9,5.5),cream,.10,radius=.18);box((X0,0,1.05),(1.28,7.98,.62),red,.05,radius=.18);box((X0,0,5.32),(1.30,8.0,.42),red,.05,radius=.18)
 for y in(-2.35,2.35):box((s*4.05,y,3.35),(.10,1.55,1.35),navy,.05);box((s*4.09,y,3.35),(.06,1.30,1.10),teal,.03)
 sticker((s*4.07,0,3.35),X*s,1.9,1.9,emblem,True)
 for y in(-3.99,3.99):box((X0,y,3.0),(.80,.10,2.6),red,.04)
 for y in(-3.6,3.6):c=V((X0,y,5.62));rod(c-Z*.1,c+Z*.12,.46,navy,16,.03);lat(c+Z*.10,Z,[(0,.38),(.45,.38),(.66,.27),(.74,.03)],beacon,14)
for sy in(-1,1):
 y=sy*3.62;box((0,y,5.62),(5.75,.78,.82),cream,.06);box((0,y+sy*.41,5.62),(5.6,.06,.62),hazard,.0)
 for k in range(4):lat((-2.72,y+sy*(.02),5.02-.0),X,[(0,.30-.0*k),(5.44,.30)],steel,12) if k==0 else None
done('R3_Station',O,'LP_Base')
RA=V((4.35,2.9,5.75));lat(RA-Z*.35,Z,[(0,.62),(.12,.70),(.40,.70),(.52,.5)],navy,18);rod(RA,RA+Z*.45,.40,orange,16,.04);done('R3_ArmBase',RA,'R3_Station')
E1=RA+V((1.35,.3,2.75));timber_(RA+Z*.25,E1,(.72,.62),orange,.05);rod(E1-Y*.36,E1+Y*.36,.40,navy,16,.04);rod(RA+Z*.35-Y*.38,RA+Z*.35+Y*.38,.42,navy,16,.04);done('R3_Arm1',RA+Z*.35,'R3_ArmBase')
H1=RA+V((3.05,-2.05,1.35));timber_(E1,H1,(.58,.50),orange,.05);d=(H1-E1).normalized();rod(H1-d*.2,H1+d*.35,.30,navy,14,.03);t=d.cross(Z).normalized()
w0=H1+d*.35;timber_(w0,w0+d*1.35,(.44,.24),steel,.03)
for a in(0,1):
 for s in(1,-1):timber_(w0+d*(1.25+.12)+t*s*.18,w0+d*2.15+t*s*.54,(.36,.25),steel,.03)
done('R3_Arm2',E1,'R3_Arm1')
for k in range(4):lifering(V((-4.55,-2.6,.30+k*.46)),Z,.95,.25,22,7,red if k%2 else orange,cream)
rod((-4.55,-2.6,0),(-4.55,-2.6,2.2),.10,steel,8);done('R3_Rings',(-4.55,-2.6,0),'R3_Station')
# 4 life jackets
R=[];n=36                                                    # his own: open at the front, because it doesn't close
for k,z in enumerate([8.55+3.05*q/12 for q in range(13)]):
 u=k/12;puff=.16+.24*abs(sin(u*pi*3))**.6+.05
 R.append([girth(z,.30+(tau-.60)*i/n,puff*(1 if 0<k<12 else .25)) for i in range(n+1)])
strip(R,orange,lambda j,i:(abs(2*i/n-1),j/12));strip([[q-(q-V((0,-.2,q.z))).normalized()*.10 for q in r][::-1] for r in(R[0],R[-1])],navy,lambda j,i:(i/n,j))
for e_ in(0,n):pipe([r[e_] for r in R],.15,navy,6)
for z in(9.05,10.05,11.05):pipe(catmull([girth(z,a,.42) for a in(-.62,-.34,-.0,.34,.62)],3),.10,navy,6);p_=girth(z,.0,.46);box(p_,(.62,.16,.34),yellow,.04)
done('R4_Jacket',(0,.1,10.3),'LP_Torso')
def jacket(p,k,d):
 d=V(d).normalized();u=Z.cross(d).normalized();b0=len(G.vs)
 for s in(1,-1):box(p+u*s*.30*k,(.52*k,.34*k,1.15*k),orange,.10*k,(u,d,Z),.12*k)
 for z in(-.22,.22):box(p+Z*z*k,(1.18*k,.40*k,.11*k),navy,.02,(u,d,Z))
 pipe(catmull([p+u*-.42*k+Z*.5*k,p+u*-.2*k+Z*.95*k,p+u*.2*k+Z*.95*k,p+u*.42*k+Z*.5*k],3),.12*k,orange,7);box(p+d*.20*k,(.20*k,.1*k,.16*k),yellow,.01,(u,d,Z))
for sx in(1,-1):
 for sy in(1,-1):
  for z,k in((4.55,.95),(3.05,.95)):t=z/DECK_Z;p=FOOT(sx,sy).lerp(TOP(sx,sy),t);jacket(V((sx*4.32,p.y*.92+sy*.1,z)),k,(sx,sy*.25,0))
done('R4_Jackets',O,'LP_Base')
# 5 and 6: the helicopter
def heli(pre,c,k,parent,ladder):
 g=lambda x,y,z:c+V((x,y,z))*k
 soft([(g(0,-.1,0),(1.28*k,1.55*k,1.22*k)),(g(0,1.0,.25),g(0,3.2,.62),.62*k,.24*k)],red,.24*k,4);oval(g(0,-.35,.22),V((0,-1,.12)),1.05*k,.80*k,teal,.03,22,4);pipe(onto([g(1.16*cos(a),-1.7,.22+.86*sin(a)) for a in[tau*i/26 for i in range(26)]],.02),.06*k,cream,6,True)
 for s in(1,-1):e=g(s*.46,-1.52,.30);ball(e,(.34*k,.16*k,.42*k),white,14,8);ball(e+V((-s*.05,-.13,-.02))*k,(.17*k,.07*k,.22*k),navy,10,6);ball(e+V((-s*.05-.05,-.20,.09))*k,.05*k,white,6,4);sticker(g(s*1.30,.15,-.05),X*s,1.0*k,1.0*k,emblem,True);pipe([g(s*.95,-1.35,-1.62),g(s*.95,-1.0,-1.72),g(s*.95,1.1,-1.72)],.09*k,steel,7);[pipe([g(s*.55,y,-1.0),g(s*.95,y*1.1,-1.72)],.07*k,steel,6) for y in(-.6,.6)]
 box(g(0,3.35,1.05),(.14*k,.75*k,1.05*k),cream,.03*k);box(g(0,3.15,.62),(1.5*k,.42*k,.10*k),cream,.02*k);rod(g(0,.05,1.1),g(0,.05,1.72),.13*k,steel,10);pipe([g(x,-1.62+abs(x)*.4,-.42-.12*(1-(x/.5)**2)) for x in(-.5,-.25,0,.25,.5)],.045*k,mouth,6)
 if ladder:
  for s in(1,-1):pipe([g(s*.28,-.1,-1.1),g(s*.30,-.05,-2.3),g(s*.26,.1,-3.6),g(s*.30,.05,-4.9)],.045*k,rope,5)
  for i in range(8):z=-1.5-.46*i;rod(g(-.29,0,z),g(.29,0,z),.05*k,wood,6)
 done(pre+'_Heli',c,parent)
 r=g(0,.05,1.72);rod(r-Z*.1*k,r+Z*.14*k,.24*k,navy,12)
 for i in range(4):a=tau*i/4+.4;d=V((cos(a),sin(a),0));timber_(r+d*.1*k,r+d*2.75*k,(.34*k,.07*k),cream,.01*k);timber_(r+d*2.35*k,r+d*2.78*k,(.36*k,.08*k),red,.01*k)
 done(pre+'_Rotor',r,pre+'_Heli');r=g(.16,3.35,1.05)
 for i in range(3):a=tau*i/3;timber_(r,r+V((0,cos(a),sin(a)))*.62*k,(.10*k,.05*k),cream,.005*k)
 done(pre+'_TailRotor',r,pre+'_Heli')
heli('R5',V((-4.4,-1.2,19.4)),1.0,'LP_Platform',True)
# 6 Nobody Gets Left Behind: a landing pad on his head
PD=HEAD+V((0,.55,2.75));lat(PD,Z,[(-.85,.75),(-.55,1.2),(-.30,2.9),(-.22,3.65),(0,3.80),(.14,3.80),(.14,.02)],navy,36);ring(PD+Z*.12,Z,3.66,.13,yellow,36,6);sticker(PD+Z*.16,Z,4.8,4.8,emblem,True,up=Y)
for i in range(12):a=tau*i/12;ball(PD+V((3.72*cos(a),3.72*sin(a),.26)),.15,beacon,7,4)
for i in range(4):a=tau*i/4+pi/4;d=V((cos(a),sin(a),0));timber_(PD+d*.9-Z*1.15,PD+d*2.9-Z*.22,(.22,.22),red)
done('R6_Pad',PD,'LP_Head')
heli('R6',PD+V((0,-.35,2.75)),1.45,'R6_Pad',False)
HL=V((0,2.05,14.3));lifering(HL,V((0,-1,.12)),3.55,.42,44,10,halo,cream);ring(HL+V((0,.1,0)),V((0,-1,.12)),4.15,.07,halo,44,5)
for i in range(16):a=tau*(i+.5)/16;d=X*cos(a)+Z*sin(a);lat(HL+d*4.35,d,[(0,.13),(.10,.13),(.75 if i%2 else 1.15,.015)],halo,6,False)
done('R6_Halo',HL,'LP_Base')
for s,n in((1,'L'),(-1,'R')):                                # small wings, with much too few feathers
 p=V((s*2.35,2.55,12.3))
 for i in range(6):a=radians(62-i*24);l=2.9-.28*i;d=V((s*cos(a),.22,sin(a)));q=p+V((0,.05*i,-.10*i));pipe([q,q+d*l*.35,q+d*l*.75,q+d*l],[.24,.40,.34,.08],cream if i%2 else white,8,flat=.30,up=Y)
 ball(p,(.42,.30,.55),cream,12,7);done('R6_Wing_'+n,p,'LP_Base')
taxisign('R6_TaxiSign',PD+V((-3.1,-1.9,1.55)),'R6_Pad')
