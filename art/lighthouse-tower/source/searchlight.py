# Searchlight: burn them. Uses the eye and everything in front of it. Runs inside build.py.
cx=lambda t:X*cos(t)+Z*sin(t)                   # a direction around the line of sight
# 1 · brighter bulb: hot orange iris, a sunburst of cooling fins
irisp('S1_Iris',hotiris)
start()
for i in range(28):
 t=tau*(i+.5)/28;d=cx(t)
 if abs(cos(t))>.975 or sin(t)>.8:continue
 L=.62 if i%2 else .84;n=X*-sin(t)+Z*cos(t);r=HR-.06
 slab(E+Y*.02,Y,d,n,[(-.95,r*.90),(.62,r*.93),(.5,r+L*.6),(.12,r+L),(-.5,r+L),(-.86,r+L*.45)][::-1],.085,orange,.02)
ring(E+F*.62,F,HR+.10,.10,hot,56,8);ring(E+Y*.45,F,HR+.08,.07,red,56,6)
done('S1_Fins',E,'GL_Pitch')
# 2 · follow spot: a theatre lamp frame with four flaps, and a seat for nobody
FY=-2.22;W2=2.96
start();q=rect(2*W2+.34,2*W2+.34,.9,5);i_=rect(2*W2-.1,2*W2-.1,.85,5);rows=[]
for y,pl in((FY+.14,i_),(FY+.14,q),(FY-.14,q),(FY-.14,i_)):rows.append([E+V((a,y,b)) for a,b in pl])
join(rows,rub,len(q),False,False,True)
for a in(45,135,225,315):d=cx(radians(a));rod(E+d*(HR-.02)+F*.7,E+d*3.42+F*(-FY-.1),.075,steel,8);bolt(E+d*3.55+F*(-FY+.14),F,.1,brass)
for s in(-1,1):box(E+V((s*(W2+.02),FY+.0,2.35)),(.3,.42,.34),orange,.04)
done('S2_Frame',E,'GL_Pitch')
def flap(n,a,op):
 'hinged on the frame. Turn it on its own hinge to open and close the light'
 start();u=cx(radians(a)-pi/2);d=cx(radians(a));h=E+d*(W2+.02)+F*(-FY+.16);w=(F*cos(radians(op))+d*sin(radians(op)));k=u.cross(w)
 slab(h+w*.74,u,w,k,[(-1.95,-.62),(1.95,-.62),(2.25,.55),(2.1,.7),(-2.1,.7),(-2.25,.55)],.07,rub,.02);slab(h+w*.74-k*.045*(1 if k.dot(d)<0 else -1)*-1,u,w,k,[(-1.7,-.42),(1.7,-.42),(1.92,.42),(-1.92,.42)],.03,orange)
 for x in(-1.3,0,1.3):rod(h+u*(x-.25),h+u*(x+.25),.085,brass,10)
 done(n,h,'GL_Pitch')
for n,a,op in(('T',90,34),('B',270,4),('R',0,34),('L',180,34)):flap('S2_Flap_'+n,a,op)
start();c=Z*12.15+Y*3.35                         # the operator's seat
bar([Z*10.62+Y*.4,Z*10.7+Y*1.2,Z*11.0+Y*2.4,Z*11.35+Y*3.2,c-Z*.1],.26,.3,navy,X)
level(c.z,.62,.2,red,.07,24,Y*3.35);level(c.z-.14,.5,.1,rub,.02,24,Y*3.35);slab(c+Y*.62+Z*.75,X,Z,Y,rect(1.0,.62,.2,4),.16,red,.05);bar([c+Y*.3-Z*.1,c+Y*.66+Z*.05,c+Y*.7+Z*.6],.2,.07,navy,X)
for s in(-1,1):pipe([E+Y*2.35+X*s*.7-Z*.6,E+Y*2.75+X*s*.8-Z*.72,E+Y*3.0+X*s*.85-Z*.95],.06,steel,8);rod(E+Y*2.92+X*s*.83-Z*.86,E+Y*3.16+X*s*.89-Z*1.12,.1,orange,10,.02)
ring(c-Z*1.0+Y*.05,Z,.42,.04,steel,20,6);done('S2_Seat',Z*10.3,'GL_Yaw')
# 3 · magnifying glass, 7 m across
GC=E+F*6.1;GR=3.25;start()
lat(GC,F,[(-.24,GR+.02),(-.28,GR+.14),(-.2,GR+.32),(.2,GR+.32),(.28,GR+.14),(.24,GR+.02),(-.24,GR+.02)],brass,64,False,rep=6);ring(GC+F*.0,F,GR+.33,.07,orange,64,6)
join([[GC+F*(b*(1-(r/GR)**2)*.42)+r*cx(tau*i/40) for i in range(40)] for r,b in((GR,1),(GR*.7,1),(GR*.4,1),(.03,1))],glass+cream,40,True,False)
join([[GC-F*((1-(r/GR)**2)*.42)+r*cx(tau*i/40) for i in range(40)] for r in(.03,GR*.4,GR*.7,GR)],glass+cream,40,True,False)
for t0,t1,r in((2.0,2.75,.80),(1.78,1.9,.80),(2.15,2.5,.64)):
 k=10;rr_=[[GC+F*(.42*(1-q*q)+.03)+GR*q*cx(t0+(t1-t0)*i/k) for i in range(k+1)] for q in(r,r+.07)];join(rr_[::-1],lotion,k+1,True,False,False,None,False)
d=cx(radians(-48));n_=GC+d*(GR+.3);rod(n_-d*.05,n_+d*.55,.27,brass,20,.03);rod(n_+d*.5,n_+d*.72,.42,navy,20,.05)
lat(n_+d*.7,d,[(0,.3),(.1,.37),(.9,.34),(1.7,.42),(2.4,.40),(2.6,.28),(2.62,.05)],wood,20);rod(n_+d*3.2,n_+d*3.42,.22,brass,16,.04)
for t in(1.1,1.35,1.6):ring(n_+d*(t+.7),d,.38,.045,orange,20,6)
a0=E+X*3.05;a1=E+V((4.35,-.35,.55));a2=E+V((4.45,-3.4,.75));a3=GC+X*(GR+.42)+Z*.3                     # jointed steel arm
rod(E+X*2.6,E+X*3.35,.36,orange,20,.04)
for a,b,r in((a0+X*.2,a1,.2),(a1,a2,.17),(a2,a3,.15)):
 rod(a,b,r,steel,12,.02);w=(b-a).normalized();rod(a+w*.4,a+w*.75,r+.06,orange,12,.02)
for q in(a1,a2):rod(q-Z*.3,q+Z*.3,.3,navy,18,.04);rod(q+Z*.28,q+Z*.38,.14,brass,6)
rod(a3-X*.3,a3+X*.12,.26,navy,16,.04)
rod(a1+Z*.42,a1.lerp(a2,.8)+Z*.42,.035,red,6)
done('S3_Glass',E,'GL_Pitch')
# 4 · sunburn: red all over and peeling, cream on the nose, a bottle that didn't help
hood('S4_Hood',burn,orange,cream,burn,True,sun)
start()                                           # cream
join([[E+V((x*w*1.12,y_,zz)) for x,zz in((-1.02,zr-.72*(zr-zb)),(-.7,zr-.38*(zr-zb)),(-.32,zr-.06*(zr-zb)+.04),(0,zr+.07),(.32,zr-.06*(zr-zb)+.04),(.7,zr-.38*(zr-zb)),(1.02,zr-.72*(zr-zb)))][::-1] for y_,zr,zb,w in((-1.62,-1.78,-2.46,.345),(-1.9,-1.75,-2.50,.385),(-2.25,-1.81,-2.52,.425),(-2.55,-1.98,-2.50,.37),(-2.78,-2.15,-2.47,.26))],lotion,7,True,False,False,None,False)
for x,y_,z,r in((0,-1.75,-1.74,.17),(.16,-2.1,-1.80,.16),(-.14,-2.35,-1.88,.15),(0,-2.05,-1.74,.2)):ball(E+V((x,y_,z)),(r*1.3,r*1.5,r*.6),lotion,12,7)
for s in(-1,1):
 for k in(0,1):p0=[sph(HR+.05,-33-k*9+q*2,s*(63+q*7)) for q in range(4)];pipe(p0,[.03,.10,.11,.03],lotion,8)
done('S4_Cream',E,'GL_Pitch')
lids('S4_',burn,navy,navy)
def peel():
 r_=random.Random(5)
 for i in range(15):                              # curls of old paint
  a=r_.uniform(0,tau);z=r_.uniform(3.6,8.5)
  if abs((a+pi/2+pi)%tau-pi)<.95:continue            # none behind the signs
  d=polar(a);u=Z.cross(d);r=1.5-.52*(z-2.95)/6.07;w=r_.uniform(.22,.4);L=r_.uniform(.35,.6);rows=[]
  for j in range(6):t=j/5;q=d*(r+.01+L*.55*sin(t*2.6))+Z*(z-L*.9*t+L*.75*t*t*t);rows.append([q-u*w*.5*(1-.4*t),q+u*w*.5*(1-.4*t)])
  join(rows,cream,2,True,False,False,None,False);G.flip=True;join([[p-d*.012 for p in q] for q in rows],burn,2,True,False,False,None,False);G.flip=False
shaft('S4_Shaft',[burn,red],peel)
start();c=X*2.18+Z*4.85;lat(c,Z,[(0,.5),(.08,.68),(.5,.72),(2.2,.70),(2.6,.62),(2.86,.36),(2.92,.33)],sun,28,rep=2);lat(c+Z*2.9,Z,[(0,.38),(.05,.42),(.5,.40),(.56,.3)],orange,20);lat(c+Z*3.45,Z,[(0,.16),(.28,.12)],lotion,12)
pipe([c+Z*3.7,c+Z*3.95+F*.05,c+Z*4.02+F*.25,c+Z*3.85+F*.38],[.13,.14,.12,.03],lotion,10)
k=10
for s,hw in((1,.95),):join([[c+polar(-pi/4+a)*.735+Z*z for a in[-hw+2*hw*i/k for i in range(k+1)]] for z in(.62,2.0)],coin,k+1,True,False,False,None,False)
n0=len(G.uvs)-4*k                                # only the lower half of the picture: SPF 0
G.uvs[n0:]=[(u,(GRID-1-coin//GRID+.012+.976*((v*GRID-(GRID-1-coin//GRID)-.012)/.976*.5))/GRID) for u,v in G.uvs[n0:]]
for z in(.35,2.35):ring(c+Z*z,Z,.71,.06,navy,28,6);bar([X*1.05+Z*(c.z+z),c-X*.6+Z*z],.2,.2,navy,Z)
done('S4_Bottle',Z*2.95,'GL_Sway')
# 5 · a second eye on a stalk that looks the other way
C5=E+V((3.3,1.3,5.5));start();q0=E+V((2.95,0,.5))
pts=curve(q0,q0+V((.7,.1,2.2)),C5+V((1.1,.1,-3.0)),C5-Z*1.0,16);pipe(pts,[.24-.05*i/16 for i in range(17)],teal,12)
for i in range(1,16):w=(pts[i+1]-pts[i-1]).normalized() if i<16 else Z;ring(pts[i],w,.235-.05*i/16,.05,navy if i%3 else orange,14,6)
rod(q0-Z*.25,q0+Z*.2,.38,navy,18,.05);lat(C5-Z*1.12,Z,[(0,.22),(.1,.5),(.28,.66),(.42,.62)],brass,22)
done('S5_Stalk',Z*10.3,'GL_Yaw')
start();eyeball(C5,.95,F,iris2,.48,36,28);done('S5_Eye',C5,'GL_Yaw')
start();G0=E;at=shell(C5,.99,32,152,teal,82,10,20,.06);pipe([at(32,-80+160*i/18,-.02) for i in range(19)],.05,navy,6);at2=shell(C5,.99,-46,-140,teal,82,7,20,.06);pipe([at2(-46,-80+160*i/18,-.02) for i in range(19)],.05,navy,6)
for f in(-50,-18,18,50):a=at(32,f);o=(a-C5).normalized();pipe([a,a+o*.2+Z*.06,a+o*.32+Z*.24],[.045,.035,.006],navy,6)
pipe([C5+V((x,-1.02+.5*abs(x)**2,.82+.16*(1-abs(x)*1.4))) for x in(-.62,-.35,0,.35,.62)],[.05,.13,.15,.13,.05],cream,8)
done('S5_Lid',C5,'S5_Eye')
# 6 · high noon: her head is a small sun with a cowboy hat
hood('S6_Sun',sunface,flame,flame,orange,True,sun)
def tongues(name,count,y,r0,L0,L1,w,lean,seed,skip=0,top=2,low=1):
 start();r_=random.Random(seed)
 for i in range(count):
  t=tau*(i+.5)/count
  if abs(cos(t))>skip>0 or sin(t)>top:continue
  d=cx(t);n=X*-sin(t)+Z*cos(t);L=(L0 if i%2 else L1)*r_.uniform(.9,1.1)*(low+(1-low)*min(1,1+sin(t)));b=E+Y*y+d*r0;k=9;pts=[b+d*L*j/k+n*(.42*sin(j/k*4.4)*L*.42*(j/k)**.5)+F*lean*(j/k)**2 for j in range(k+1)]
  rows=[]
  for j,p in enumerate(pts):
   q=w*(1-(j/k)**1.25)*(1+.35*sin(min(1,j/k*2.2)*pi))+.004;tt=(pts[min(j+1,k)]-pts[max(j-1,0)]).normalized();s=tt.cross(Y).normalized();rows.append([p-s*q,p-Y*q*.42,p+s*q,p+Y*q*.42])
  join(rows,flame,4,True,False)
 done(name,E,'GL_Pitch')
tongues('S6_Flames',20,1.5,HR-.75,2.6,3.4,.66,.1,3,0,.66,.5)
tongues('S6_Corona',30,-.72,HR-.12,.62,.95,.25,.12,4,.97)
start();h=E+Z*(HR+.02)                            # the hat
rows=[]
for r,z in((1.2,.02),(1.9,.0),(2.9,.0),(3.75,.10),(4.1,.22),(4.16,.32),(4.05,.36),(3.7,.24),(2.9,.13),(1.95,.14)):
 rows.append([h+polar(tau*i/52)*r*(1+.06*abs(cos(tau*i/52)))+Z*(z+.62*(r/4.1)**3*abs(cos(tau*i/52))**2.4-.34*(r/4.1)**2*abs(sin(tau*i/52))**2) for i in range(52)])
join(rows,felt,52,True,False,rep=6)
crown=lambda z,r,p:[h+Z*(z-p*(abs(sin(tau*i/52))<.0)-p*max(0,1-abs(cos(tau*i/52))*2.6)*.0)+V((r*cos(tau*i/52)*1.0,r*sin(tau*i/52)*1.12,0)) for i in range(52)]
join([crown(.1,2.0,0),crown(.5,1.96,0),crown(1.4,1.8,0),crown(2.3,1.62,0),crown(2.75,1.42,0),crown(2.9,1.15,0),crown(2.78,.8,0),crown(2.5,.45,0),crown(2.42,.05,0)],felt,52,True,False,rep=4)
join([crown(.18,2.05,0),crown(.2,2.09,0),crown(.78,2.0,0),crown(.8,1.95,0)],red,52,True,False,rep=4)
q=h+F*2.27+Z*.48;fs=star(.62,.29);slab(q,X,Z,F,fs,.14,brass,.03);fan(q+F*.075,X,Z,fs,sun,.62)
for i in range(3):slab(h+V((2.0+.0*i,-.55+.42*i,.95)),Y,V((.28,0,1)).normalized(),V((1,0,-.28)).normalized(),[(-.09,-.55),(.09,-.55),(.2,.2),(.05,.75),(-.12,.2)],.05,(red,cream,orange)[i],.01)
rod(h+Z*2.3,h+Z*2.72,.4,red,20,.05);done('S6_Hat',E,'GL_Pitch')
C6=h+Z*3.5;start();eyeball(C6,.98,F,iris2,.48,36,28);done('S6_SmallEye',C6,'S6_Hat')
start();at=shell(C6,1.02,30,150,orange,82,9,18,.06);pipe([at(30,-80+160*i/16,-.02) for i in range(17)],.05,navy,6)
z=C6+Z*.86;lat(z,Z,[(0,.4),(-.02,1.32),(.05,1.38),(.10,1.3),(.09,.66),(.62,.58),(.80,.44),(.72,.1)],felt,28,rep=2);lat(z,Z,[(.1,.68),(.26,.66)],red,28,False)
pipe([C6+V((x,-1.02+.5*x*x,.60+.1*(1-abs(x)*1.4))) for x in(-.55,-.3,0,.3,.55)],[.04,.1,.12,.1,.04],cream,8)
done('S6_SmallHat',C6,'S6_SmallEye')
start();q=F*1.32+Z*7.25;fs=star(1.45,.68);t=radians(-9);U=X*cos(t)+Z*sin(t);W=Z*cos(t)-X*sin(t);slab(q,U,W,F,fs,.22,brass,.05);fan(q+F*.115,U,W,[(a*.93,b*.93) for a,b in fs],T['star'],1.36)
for a,b in [fs[i] for i in range(0,10,2)]:ball(q+U*a+W*b,.17,brass,10,6)
rod(F*.9+Z*7.25,q,.4,navy,12)
bz=lambda a:Z*(3.62-.34*sin(a))                   # a belt with light bulbs for bullets, worn low on one side
rows=[[polar(tau*i/44)*(1.47+o)+bz(tau*i/44*1.0+pi/2*0)+Z*q_ for i in range(44)] for q_,o in((-.22,.06),(-.2,.13),(.2,.10),(.22,.03))];join(rows,wood,44,False,False,rep=6)
for i in range(18):
 a=tau*i/18+.09
 if abs((a+pi/2+pi)%tau-pi)<.42:continue
 d=polar(a);p=d*1.63+bz(a);lat(p-Z*.26,Z,[(0,.075),(.24,.085)],brass,10);lat(p-Z*.02,Z,[(0,.07),(.12,.13),(.24,.13),(.34,.05)],hot,10)
p=F*1.63+bz(-pi/2);slab(p,X,Z,F,rect(.95,.72,.16,4),.14,brass,.04);slab(p+F*.08,X,Z,F,rect(.6,.38,.08,3),.05,sun,.01)
done('S6_Badge',Z*2.95,'GL_Sway')
lids('S6_',orange,burn,burn)
