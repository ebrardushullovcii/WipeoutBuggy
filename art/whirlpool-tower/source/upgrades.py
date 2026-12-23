# All twelve tiers and the extra pieces. Runs inside build.py.
def again(name,other,parent,M):return link(name,P[other].data,parent,M)
def swirl(R,z,dip,n=40,K=(1,.8,.58,.36,.16,.03),wob=.05):
 'a round piece of whirlpool around the origin, seen from above. Turns clockwise'
 b=len(G.vs)
 for q in K:
  for i in range(n):a=tau*i/n;G.vs.append(V((R*q*sin(a),-R*q*cos(a),z-dip*(1-q)**1.6+wob*sin(a*5-7*log(max(q,.05)))*q)))
 for j in range(len(K)-1):
  for i in range(n):p=(i+1)%n;f=lambda J,I:(.5+.475*K[J]*sin(tau*I/n),.5-.475*K[J]*cos(tau*I/n));face([b+j*n+i,b+j*n+p,b+(j+1)*n+p,b+(j+1)*n+i],TN['whirl'],[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)],True,True)
def sheetfall(top,bot,w0,w1,m=spill,k=6,bulge=.5):
 'falling water between two points, seen from both sides'
 top,bot=V(top),V(bot);out=V((bot.x-top.x,bot.y-top.y,0));out=out.normalized() if out.length>.01 else V((top.x,top.y,0)).normalized();u=Z.cross(out)
 def f(u_,v):t=v;p=top.lerp(bot,t);p=V((top.x+(bot.x-top.x)*sin(t*pi/2)**.8,top.y+(bot.y-top.y)*sin(t*pi/2)**.8,top.z+(bot.z-top.z)*t**1.5));return p+u*(u_-.5)*2*(w0+(w1-w0)*t)*(1+.12*sin(t*9+u_*7))+out*.10*sin(u_*pi)
 sheet_grid(f,4,k,m,flip=False);sheet_grid(lambda a,b:f(a,b)-out*.05,4,k,m,flip=True)
# ═════════ SPIN CYCLE ═════════
start();DS=(4.55,5.25,2.45)                            # 1 · a second, much wider bowl, always overflowing
loft([(3.55,1.75,1.8,1.9),(3.75,2.6,3.0,2.1),(4.1,3.8,4.5,2.35),(4.62,*DS)],porc,56,3);loft([(4.62,DS[0]-.12,DS[1]-.12,DS[2]-.08),(4.3,3.6,4.3,2.25),(4.2,2.4,2.8,2.05)],porc2,56,2)
ringo(4.66,*DS,.17,gold,56,8);ringo(4.14,DS[0]-.68,DS[1]-.68,DS[2]-.05,.08,purple,56,6)
loft([(4.56,DS[0]-.15,DS[1]-.15,DS[2]-.1),(4.56,2.3,2.7,2.0)],spill,56,2)
def veil(u,v,o=0):
 a=(u-.5)*tau*.80;w=.55+.45*sin(a*9+1.2)*sin(a*4);k=1.005+.10*sin(v*pi/2)**.7+.012*sin(a*23)*v;p=plan(a,*DS)*(k+o);return p+Z*(4.80+.10*sin(min(1,v*4)*pi)-(.70+.72*w)*v**1.5)
sheet_grid(veil,84,5,spill,lambda u,v:(tw(u*12+1e-6) if 0<u<1 else 0,1-v),flip=True);sheet_grid(lambda u,v:veil(u,v,-.012),84,5,spill,lambda u,v:(tw(u*12+1e-6) if 0<u<1 else 0,1-v))
for i in range(26):a=(i/25-.5)*tau*.78;p=veil(i/25,1);ball(p-Z*.05,(.17,.17,.13),foam,7,4)
for i in range(16):a=tau*i/16+.2;p=plan(a,*[x+.25 for x in DS]);p.y<1.8 and ball(p+Z*(3.2+.5*(i%3)),(.10,.10,.15),spill,7,5)
done('C1_Dish','GU_Body',Z*4.6)
def plunge():                                          # 2 · a plunger as long as a truck, carried like a sceptre
 rod(-X*3.0,X*4.1,.17,purple,14,.03);[rod(X*x,X*(x+.22),.24,gold,14,.03) for x in(-2.9,-1.7,-.9,.7,2.6)];ball(-X*3.1,.34,gold,14,9);lat(X*3.9,X,[(0,.2),(.12,.42),(.36,.42),(.5,.3)],gold,18)
 lat(X*4.35,X,[(0,.32),(.25,.62),(.65,1.02),(1.15,1.28),(1.45,1.32),(1.62,1.48),(1.78,1.50),(1.86,1.40),(1.80,1.18),(1.2,1.02),(.7,.6)],red,28,True)
start();plunge();M0=GRIP@Matrix.Translation((.75,0,0));put('C2_Plunger','GU_Hand_R',M0)
# 3 · double flush. Two smaller heads, back to back under one arch
start();AX=3.45;AY=2.95
for s in(-1,1):
 c=V((s*AX,AY,0));lat(c,Z,[(.12,.62),(.5,.62),(.6,.48),(1.5,.40)],porc,20);lat(c,Z,[(1.5,.46),(1.9,.46),(2.0,.40),(10.2,.36),(10.3,.46),(10.6,.52),(10.7,.44)],porc,16,True,lambda i,j:gold if j in(0,4,5) else porc)
 for i in range(5):ring(c+Z*(3.0+1.6*i),Z,.40,.07,gold,14,5)
 pipe([c+(polar(tau*3*t/40)*.44)+Z*(2.4+7.6*t/40) for t in range(41)],.075,purple,6)
A_=[V((AX*cos(pi*i/20),AY,10.6+2.2*sin(pi*i/20))) for i in range(21)];pipe(A_,.42,porc,14);pipe([p+F*.36 for p in A_],.12,gold,8);pipe([p-F*.36 for p in A_],.12,gold,8)
rays=[]
for i in range(1,20):                                    # a royal shell fills the arch
 pass
sheet_grid(lambda u,v:V((AX*(2*u-1)*.98,AY+.10,(10.6+2.2*sqrt(max(0,1-(2*u-1)**2)))*v+9.4*(1-v))),16,2,velvet);sheet_grid(lambda u,v:V((AX*(2*u-1)*.98,AY+.16,(10.6+2.2*sqrt(max(0,1-(2*u-1)**2)))*v+9.4*(1-v))),16,2,purple,flip=True)
beam(V((-AX,AY,9.4)),V((AX,AY,9.4)),(.3,.3),gold,.05)
done('C3_Arch','GU_Body')
start();KW,KB,KT=3.55,12.75,15.0
rows=[[V((x*w*2,AY+y*d*2,z)) for x,y in rect(1,1,.07,3)] for z,w,d in((KB-.2,2.4,.7),(KB,3.2,.95),(KB+.35,KW,1.1),(KT-.3,KW,1.1),(KT-.15,KW+.14,1.22),(KT+.05,KW+.24,1.32),(KT+.22,KW+.24,1.32),(KT+.34,KW,1.1),(KT+.45,2.9,.8))]
join(rows,porc,len(rows[0]),True,True,False,lambda i,j:gold if j in(1,4,5,6) else porc)
for sg in(-1,1):
 for h in(-1,1):b=len(G.vs);yy=AY+sg*1.112;G.vs.extend([V((h*1.72+x*sg*-1,yy,z)) for x,z in((-1.55,KB+.45),(1.55,KB+.45),(1.55,KT-.42),(-1.55,KT-.42))]);face([b,b+1,b+2,b+3],TN['cistern'],[(0,0),(1,0),(1,1),(0,1)],False)
c=V((0,AY,KT+.42));slab(c+Z*.5,X,Z,F,[(-1.5,-.55),(1.5,-.55),(1.1,.05),(.6,.5),(0,.85),(-.6,.5),(-1.1,.05)],.4,gold,.06);sticker(c+Z*.42+F*.21,F,1.05,1.05,crest,True);sticker(c+Z*.42-F*.21,Y,1.05,1.05,crest,True)
for s in(-1,1):ball(V((s*3.3,AY,KT+.6)),.30,gold,12,8);rod(V((s*3.4,AY,KT-.75)),V((s*3.98,AY,KT-.75)),.24,brass,14,.03)
done('C3_Cistern','GU_Body')
LEV=P['GU_Lever'].data;CHN=P['GU_Chain'].data
for s,n in((-1,'L'),(1,'R')):
 M=Matrix.Translation((s*3.96,AY,KT-.75))@(Matrix.Rotation(pi,4,'Z') if s<0 else Matrix());link('C3_Lever_'+n,LEV,'GU_Body',M);link('C3_Chain_'+n,CHN,'GU_Body',Matrix.Translation((s*5.21,AY,KT-.87)))
start();loft([(0,2.05,2.1,2.4),(.22,2.0,2.05,2.35)],gold,40,1,cap=(True,True));FT=finish('C3_Foot',MATS)
TK=.72;TWIN={s:Matrix.Translation((0,1.55,1.86-1.86*TK))@Matrix.Rotation(s*radians(45),4,'Z')@Matrix.Translation((0,-3.05,0))@Matrix.Scale(TK,4) for s in(-1,1)}
HEAD=['Bowl','Seat','Water','Tongue','Lid','Upper_L','Upper_R','Brow_L','Brow_R','Crown','Eye_L','Eye_R']
def twin(pre,parts,suffix,par=None):
 for s,n in((-1,'L'),(1,'R')):
  for q in parts:
   src='GU_'+q;pa=P[src].parent.name;pa='C3_Lid_'+n if pa=='GU_Lid' else 'C3_Foot_'+n
   link(f'{pre}_{q}_{n}',{'Bowl':BOWL2,'Lid':LID2,'Crown':CROWN2}.get(q,P[src].data),pa,TWIN[s]@WM[src])
for s,n in((-1,'L'),(1,'R')):link('C3_Foot_'+n,FT,'GU_Body',TWIN[s]@Matrix.Translation((0,0,1.75)))
twin('C3',HEAD,'')
link('C3_Monocle_R',MO,'C3_Lid_R',TWIN[1]@WM['GU_Monocle'])
# the plunger stands between them, both want to stir
start();plunge();put('C3_Plunger','GU_Body',Matrix.Translation((0,-3.0,5.0))@Matrix.Rotation(-pi/2,4,'Y')@turn(0,'X'))
# 4 · dizzy
start();disc(.72,spiral,.03,k=(1,.72,.42,.14,.02));ball(O,1.0,ivory,30,16);SPI=finish('C4_Spiral',MATS)
for h in'LR':
 for e in'LR':src=f'C3_Eye_{e}_{h}';link(f'C4_Spiral_{e}_{h}',SPI,'C3_Lid_'+h,WM[src])
start()
def rubberfish(p,yaw,k,m=fish):
 i0=len(G.vs);ball(O,(.95,.40,.55),m,12,8);slab(V((-1.15,0,0)),X,Z,F,[(.35,0),(-.35,.58),(-.18,0),(-.35,-.58)],.16,purple,.03);slab(V((.05,0,.55)),X,Z,F,[(-.45,-.12),(.35,-.12),(-.2,.38)],.12,purple,.02)
 for s in(-1,1):ball(V((.52,s*.30,.16)),.19,ivory,8,5);ball(V((.60,s*.44,.18)),.09,rub,6,4)
 ball(V((.95,0,-.02)),(.10,.17,.12),red,8,5);moved(i0,Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(.25,4,'X')@Matrix.Scale(k,4))
FZ_=11.0
for i in range(8):a=tau*i/8;rubberfish(polar(a)*5.9+Z*(FZ_+.35*sin(a*3)),a-pi/2,1.05+.14*(i%2),(fish,pink,teal)[i%3])
pipe([polar(tau*i/48)*5.9+Z*(FZ_-.02+.35*sin(tau*i/48*3)) for i in range(48)],.07,gold,6,True)
done('C4_Fish','GU_Body',Z*FZ_)
# 5 · heavy duty
start();basin(steel,False,iron,.72)
for z in(2.75,4.05,5.0,5.85):
 i=next(i for i in range(len(BL)-1) if BL[i+1][0]>=z);a,b=BL[i],BL[i+1];t=(z-a[0])/(b[0]-a[0]);q=[x+(y-x)*t+.06 for x,y in zip(a,b)];ringo(z,q[1],q[2],q[3],.13,iron,40,5,.17)
 for j in range(12):p=plan(tau*j/12,q[1]+.12,q[2]+.12,q[3]+.12)+Z*z;bolt(p,V((p.x,p.y,0)).normalized(),.13,steel)
IB=finish('C5_Bowl',MATS)
for s,n in((-1,'L'),(1,'R')):link('C5_Bowl_'+n,IB,'C3_Foot_'+n,TWIN[s])
VC=V((0,-2.75,3.3));start();rod(V((0,.6,3.3)),VC-F*.0,.42,iron,16,.04);[rod(V((0,y,3.3)),V((0,y-.25,3.3)),.56,steel,8,.03) for y in(-.4,-2.0)];pipe(curve(V((0,-.6,3.3)),V((0,-.6,2.6)),V((0,-1.2,2.4)),V((0,-1.2,1.8)),6),.3,iron,12);done('C5_Pipe','GU_Body')
start();ring(VC,Y,1.55,.22,red,36,10);ball(VC,.42,red,16,9);ball(VC+F*.32,.22,gold,12,7)
for i in range(5):a=tau*i/5;d=X*cos(a)+Z*sin(a);rod(VC,VC+d*1.5,.15,red,8);ball(VC+d*1.55,.30,red,10,7)
done('C5_Valve','GU_Body',VC)
# 6 · the sea itself, worn like a hat
MR=8.4;MM=Matrix.Translation((0,.4,19.6))@turn(23,'X')
start();swirl(MR,0,3.4,64,(1,.86,.70,.54,.38,.24,.12,.03),.22)
sheet_grid(lambda u,v:(lambda q,a:V((MR*q*sin(a),MR*q*-cos(a),-.55-3.6*(1-q)**1.2)))(1-.9*v,tau*u),64,6,spill,lambda u,v:(tw(u*10+1e-6) if 0<u<1 else 0,v),flip=False)
rows=[]
for i in range(72):                                      # a breaking crest all the way round, leaning with the current
 a=tau*i/72;f=(i*9/72)%1;h=1-abs(2*f-1);rows.append([V(((MR+dr)*sin(a-lean*h),-(MR+dr)*cos(a-lean*h),z+z2*h)) for dr,z,z2,lean in((-.45,-.1,.0,0),(-.35,.25,.35,.02),(.0,.45,.75,.05),(.35,.25,.55,.07),(.42,-.15,.1,.04),(.1,-.65,0,0))])
join(rows,foam,6,True,False,True)
for i in range(18):a=tau*i/18+.1;ball(V((MR*1.02*sin(a),-MR*1.02*cos(a),.55+.3*(i%3))),(.34,.34,.26),foam,8,5)
put('C6_Maelstrom','GU_Body',MM)
start()                                                   # a small ship that has regrets
slab(O,X,Z,F,[(-1.5,.55),(-1.1,-.45),(1.0,-.45),(1.75,.75),(1.2,.5),(-1.1,.45)],1.0,wood,.12);box(V((-1.0,0,.72)),(.8,.9,.5),purple,.05);rod(V((.1,0,.4)),V((.1,0,3.1)),.08,gold,8)
sheet_grid(lambda u,v:V((.12+.55*sin(pi*v)*(1-.3*u),(u-.5)*1.9*(1-.25*v),.95+1.85*v)),6,6,sail);sheet_grid(lambda u,v:V((.08+.55*sin(pi*v)*(1-.3*u),(u-.5)*1.9*(1-.25*v),.95+1.85*v)),6,6,sail,flip=True)
slab(V((.45,0,3.25)),X,Z,F,[(-.35,-.18),(.4,0),(-.35,.2)],.05,red,0)
for s in(-1,1):ball(V((1.12,s*.42,.38)),.22,ivory,10,6);ball(V((1.22,s*.58,.40)),.10,rub,8,5)
put('C6_Ship','C6_Maelstrom',MM@Matrix.Translation((4.9,-2.6,-.05))@Matrix.Rotation(radians(-118),4,'Z')@turn(-10,'Y')@Matrix.Scale(1.05,4))
start();lat(O,Z,[(15.2,.8),(16.0,.95),(17.0,1.25),(17.9,1.75)],spill,24,False,rep=4)
for i in range(5):a=tau*i/5;pipe([bn_:=V((sin(a-t*2.6)*(1.0+.75*t**2),.4-.0-cos(a-t*2.6)*(1.0+.75*t**2)+.0,15.3+2.6*t)) for t in[j/8 for j in range(9)]],[.10+.08*j/8 for j in range(9)],foam,6)
for i in range(14):a=tau*i/14;ball(V((1.3*sin(a),AY*.0+.3-1.3*cos(a),15.4+.15*(i%2))),.42,foam,8,6)
G.vs=[V((p.x,p.y+(1.6 if p.z<16 else 1.6*(18-p.z)/2),p.z)) for p in G.vs]
done('C6_Spout','GU_Body',Z*15.2)
# ═════════ PLUGHOLE ═════════
# 1 · a pipe that winds around him, with a gauge that measures his thirst
def bigpipe(pts,gp,r=.36):
 C=[]
 for i in range(len(pts)-1):a,b,c,d=[V(q) for q in(pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)])];C+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in(0,.25,.5,.75)]
 C.append(V(pts[-1]));pipe(C,r,brass,14)
 for j in range(3,len(C)-2,7):t=(C[j+1]-C[j-1]).normalized();rod(C[j]-t*.16,C[j]+t*.16,r+.13,gold,14,.03)
 gp=V(gp);rod(gp-F*.38,gp+F*.10,1.42,gold,32,.05);rod(gp+F*.05,gp+F*.22,1.28,navy,32,.04);sticker(gp+F*.235,F,2.44,2.44,gauge,True);sticker(gp-F*.39,Y,2.2,2.2,crest,True);ball(gp+Z*1.55,.22,red,12,8)
RP=3.42
start();bigpipe([(-2.0,3.4,.4),(-2.9,3.1,1.3),(-3.2,2.0,2.15)]+[(RP*cos(a)*1.0,RP*sin(a),2.35+1.05*(a-2.6)/6.28) for a in[2.6+tau*i/12 for i in range(1,13)]]+[(-3.5,2.9,4.6),(-4.0,3.0,6.2),(-4.5,2.6,8.0),(-4.7,2.3,9.0)],(-4.75,2.1,10.3));done('P1_Pipe','GU_Body')
start();bigpipe([(-2.2,3.6,.4),(-3.2,3.6,1.4),(-3.55,3.2,2.2),(-3.6,2.4,3.2),(-3.1,2.3,4.2),(-2.75,3.2,5.2),(-3.4,3.8,6.1),(-4.25,3.3,7.0),(-4.1,2.4,8.0),(-4.6,2.2,9.0)],(-5.3,2.2,10.6));done('C3_P1_Pipe','GU_Body')
# 2 · two shower heads, always running
RAIN=[]
start()
for s in(-1,1):
 pts=curve(V((s*2.2,3.95,12.0)),V((s*5.4,5.0,12.1)),V((s*6.5,4.6,17.0)),V((s*4.9,.6,15.0)),12);pipe(pts,.22,brass,12);[rod(pts[j]-Z*.0,pts[j]+(pts[j+1]-pts[j]).normalized()*.22,.32,gold,12,.02) for j in(1,5,9)]
 e=pts[-1];d=V((-s*.22,-.22,-1)).normalized();rod(e-d*.1,e+d*.35,.30,gold,14,.03);lat(e+d*.3,d,[(0,.3),(.35,1.15),(.52,1.28),(.66,1.28),(.68,1.1)],chrome,28,False,lambda i,j:gold if j==2 else chrome);sticker(e+d*.96,d,2.2,2.2,navy,True);RAIN.append((e+d*.98,d))
 u,v,w=frame(d)
 for i in range(19):r=1.0*sqrt((i+.5)/19);a=i*2.4;ball(e+d*.97+u*r*cos(a)+v*r*sin(a),.055,ivory,6,4)
done('P2_Showers','GU_Body')
start();r_=rng(5)
for e,d in RAIN:
 u,v,w=frame(d)
 for i in range(30):r=1.0*sqrt((i+.5)/30);a=i*2.4;q=e+u*r*cos(a)+v*r*sin(a);t0=r_.uniform(0,2.0);l=r_.uniform(.7,1.5);g_=lambda t:q+d*t+V((u*cos(a)+v*sin(a)))*r*.12*t-Z*.03*t*t;pipe([g_(t0),g_(t0+l*.5),g_(t0+l)],[.02,.055,.03],spill,5)
 for i in range(16):r=r_.uniform(0,1.2);a=r_.uniform(0,tau);q=e+u*r*cos(a)+v*r*sin(a)+d*r_.uniform(2.6,5.0);ball(q,(.06,.06,.11),spill,6,4)
done('P2_FX_Rain','GU_Body')
# 3 · he turns into the drain
DC=V((0,-1.35,4.85));DN=V((0,-.90,.44)).normalized();DU=V((0,.44,.90)).normalized();DR=3.05
def dp_(a,r,h):return DC+X*r*sin(a)-DU*r*cos(a)*1.0+DN*h          # a=0 is the bottom
def dloft(pr,m,n=52,flip=False,cols=None):
 for j in range(len(pr)-1):
  (h0,r0),(h1,r1)=pr[j],pr[j+1];sheet_grid(lambda u,v:dp_(tau*u,r0+(r1-r0)*v,h0+(h1-h0)*v),n,1,cols[j] if cols else m,lambda u,v:(tw(u*8+1e-6) if 0<u<1 else 0,v),flip=flip)
start();loft([(1.86,2.0,2.05,2.35),(2.05,1.95,2.0,2.3),(2.3,1.6,.9,2.15),(2.8,1.45,-.35,2.1),(3.6,1.5,-1.0,2.15),(4.6,1.5,-1.25,2.15),(5.4,1.2,-1.45,2.1),(5.8,.7,-1.6,1.95)],porc,44,4,cap=(False,True));ringo(2.0,2.0,2.05,2.35,.09,gold,44,6)
dloft([(-2.6,1.1),(-2.0,1.7),(-1.2,2.35),(-.4,2.85),(0,3.05),(.22,3.12)],porc,flip=False);dloft([(.22,3.12),(.40,3.02),(.42,2.75),(.25,2.55)],gold)
pr=[(.25,2.55),(-.5,2.3),(-1.3,1.7),(-2.2,.9)];dloft(pr,mouth)
for i in range(16):a=tau*(i+.5)/16;bolt(dp_(a,2.9,.40),DN,.12,purple)
for s in(-1,1):
 pts=[V((s*1.05,.4,3.3)),V((s*1.45,1.25,2.9)),V((s*1.42,1.6,3.6)),V((s*1.40,2.0,4.1)),V((s*1.35,2.45,3.6)),V((s*1.25,2.6,2.7)),V((s*1.2,2.6,2.0))];C=[]
 for i in range(len(pts)-1):a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)];C+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in(0,.33,.67)]
 pipe(C+[pts[-1]],.46,porc,12)
done('P3_Drain','GU_Body',DC)
DM=Matrix((X,-DU.cross(X).cross(DU)*0+DU.cross(-X).cross(DU)*0+DU,DN)).transposed().to_4x4() if 0 else Matrix((X,DU,X.cross(DU))).transposed().to_4x4()
FL_=1 if X.cross(DU).dot(DN)>0 else -1
start();lat(-Z*1.9,Z,[(0,.02),(.02,1.3),(1.2,2.2),(1.75,2.42)],TN['hole'],40,False)
for i in range(5):
 P_,Q_=[],[]
 for j in range(13):t=j/12;r=2.35*(1-.80*t);a=tau*i/5+1.75*log(1-.80*t);P_.append(V((r*cos(a),r*sin(a),-.18-1.35*t)));Q_.append(.17*(1-t)**.8+.02)
 pipe(P_,Q_,spill if i%2 else foam,7)
for i in range(9):a=i*2.4;r=.5+.2*i;ball(V((r*cos(a),r*sin(a),-.35-.10*(9-i))),(.09,.09,.09),spill,6,4)
put('P3_Vortex','GU_Body',Matrix.Translation(DC-DN*.35)@(DM if FL_>0 else DM@Matrix.Rotation(pi,4,'X')))
start()                                                   # the chrome grid: his new teeth
for r,k in((2.62,.17),(1.55,.12)):pipe([dp_(tau*i/40,r,.30+.10*(r<2)) for i in range(40)],k,chrome,8,True)
for i in range(5):x=(i-2)*.92;h=sqrt(max(0,2.55**2-x*x));a=[DC+X*x+DU*h*t+DN*(.34+.16*(1-t*t)) for t in(-1,-.5,0,.5,1)];pipe(a,.16,chrome,8)
for i in range(5):
 x=(i-2)*.92;h=sqrt(max(0,2.55**2-x*x));q=DC+X*x-DU*(h*.92)+DN*.5;slab(q+DU*.34,X,DU,DN,[(-.30,-.40),(.30,-.40),(.26,.22),(.14,.44),(-.14,.44),(-.26,.22)],.20,gold if i==3 else ivory,.05)
done('P3_Grid','GU_Body',dp_(0,2.62,.3))
start();n=26;NK=[]
for i in range(n+1):a=pi*(i/n)*1.24-pi*.62;NK.append(dp_(a,3.42-.05*cos(a*2),.42)+Z*(-.30*cos(a)))
for j in range(n):
 a,b=NK[j],NK[j+1];t=(b-a).normalized();c=(a+b)/2;e=(DN if j%2 else t.cross(DN)).normalized();L=(b-a).length*.72;pipe([c+t*L*cos(tau*q/8)+e*.17*sin(tau*q/8) for q in range(8)],.06,gold,5,True)
PG=NK[n//2]+V((0,-.22,-.35));pd=V((0,-.93,.36)).normalized();ring(PG+Z*.10,X,.26,.07,chrome,16,6);q=PG-Z*.55;rod(q-pd*.35,q+pd*.0,.80,rub,28,.06,.92);rod(q,q+pd*.12,.96,rub,28,.04);sticker(q+pd*.125,pd,1.25,1.25,crest,True)
done('P3_Plug','GU_Body',NK[n//2])
start()                                                   # Spin cycle 1 on the drain: a wide lower lip that spills over
def lip_(u,v):a=(2*u-1)*radians(76);k=1-.35*abs(2*u-1)**4;return dp_(a,2.88+1.22*v*k,-.55+.50*v**2)
sheet_grid(lip_,40,6,porc,lambda u,v:(tw(u*6+1e-6) if 0<u<1 else 0,v));sheet_grid(lambda u,v:lip_(u,v)-DN*.16,40,4,porc,flip=True);pipe([lip_(i/40,1)-DN*.07 for i in range(41)],.15,gold,8);sheet_grid(lambda u,v:lip_(.04+.92*u,.12+.80*v)+DN*.05,36,3,spill)
def fall_(u,v,o=0):a=.14+.72*u;p=lip_(a,1);return V((p.x*(1+.02*v),p.y-.22*sin(v*pi/2)-o,max(.25,p.z+.08-(p.z-.1)*min(1,v*(.55+.40*sin(u*31)*sin(u*13)))**1.5)))
sheet_grid(fall_,44,5,spill,lambda u,v:(tw(u*7+1e-6) if 0<u<1 else 0,1-v));sheet_grid(lambda u,v:fall_(u,v,-.05),44,5,spill,lambda u,v:(tw(u*7+1e-6) if 0<u<1 else 0,1-v),flip=True)
done('P3_C1_Lip','GU_Body',DC)
# 4 · fat cheeks and a napkin. Somebody is still in there
start()
for s in(-1,1):
 c=V((s*2.85,-1.35,7.0));ball(c,(1.25,1.45,1.25),porc,24,15);ball(c+V((s*.42,-.98,.05)),(.56,.40,.46),pink,14,8)
 pipe([V((s*1.6,.9,6.9)),V((s*2.4,1.9,6.6)),V((s*2.9,1.0,6.6))],.10,gold,6)
done('P4_Cheeks','GU_Body',V((0,-1.5,6.9)))
start()
def bib(u,v,o=0):x=(2*u-1);w=2.25+.35*v-.9*max(0,v-.75)*4*abs(x)**3*.4;return V((x*w,-3.55-.48*sin(min(1,.25+v*2)*pi/2)*(1-.45*x*x)-.03*sin(u*19)*v-o,3.05-2.35*v*(1-.16*x*x)+.55*x*x*(1-v)))
sheet_grid(bib,18,8,napkin,lambda u,v:(u,1-v));sheet_grid(lambda u,v:bib(u,v,-.05),18,8,paper,flip=True) if 0 else sheet_grid(lambda u,v:bib(u,v)+Y*.05,18,8,paper,flip=True)
G.vs=[V((-p.x,p.y,p.z)) if 0 else p for p in G.vs]
for s in(-1,1):pipe([bib(.5+.5*s,0),V((s*3.1,-2.2,3.9)),V((s*3.1,-.4,4.4))],[.16,.14,.12],paper,8);slab(V((s*2.95,2.3,5.9)),X,Z,F,[(-.2*s,0),(.9*s,.6),(1.2*s,-.1),(.8*s,-.7)][::s],.18,paper,.03)
done('P4_Napkin','GU_Body',V((0,-3.3,3.1)))
start();LGC=V((1.75,-2.75,6.6))                              # a pair of legs that did not chew enough
for k,(s,b) in enumerate(((-1,.35),(1,-.25))):
 h=LGC+X*s*.30;kn=h+V((s*.25,-.85,.55+b*.5));f=kn+V((s*.12,-.55,.75+b));pipe([h,kn,f],[.21,.17,.13],TN['orange'] if 0 else pink,9);d=(f-kn).normalized();slab(f+d*.12+V((0,-.12,0)),X,V((0,-.55,.84)).normalized(),d,[(.17*sin(tau*i/12),.36*cos(tau*i/12)) for i in range(12)],.10,teal,.02)
ball(LGC+V((0,.15,-.05)),(.55,.40,.42),teal,14,9)
done('P4_Legs','GU_Body',LGC)
# 5 · blocked pipes
PF=[]
start()
for i,(s,y,x1,zt,r) in enumerate(((-1,1.7,6.0,6.2,.40),(1,2.0,5.6,10.2,.42),(-1,3.5,5.7,7.0,.36),(1,1.1,6.7,8.2,.36))):
 a=V((s*2.0,y+.4,4.2 if i<2 else 3.95));kx=s*x1;pts=[a,V((s*3.1,y+.2,a.z)),V((kx*.86,y,a.z+.25)),V((kx,y,a.z+1.5)),V((kx-s*.35,y,a.z+2.6)),V((kx+s*.25,y,zt-1.0)),V((kx+s*.1,y,zt))];C=[]
 for k in range(len(pts)-1):p0,p1,p2,p3=pts[max(0,k-1)],pts[k],pts[k+1],pts[min(len(pts)-1,k+2)];C+=[.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3) for t in(0,.33,.67)]
 C.append(pts[-1]);pipe(C,r,brass if i%2 else TN['porc'],14);t=(C[-1]-C[-2]).normalized();lat(C[-1]-t*.1,t,[(0,r+.05),(.05,r+.2),(.35,r+.24),(.42,r+.10),(.30,r-.08)],gold,18,False);PF.append((C[-1]+t*.25,r))
 for j in(4,9,14):t=(C[j+1]-C[j-1]).normalized();rod(C[j]-t*.14,C[j]+t*.14,r+.11,gold,14,.02)
 if i==3:q=C[-1]+V((0,-.1,.55));slab(q,(X*.95+Z*.3),V((-.28,0,.96)),F,[(.42*sin(tau*k/16)*(1.1 if cos(tau*k/16)>0 else .9),1.0*cos(tau*k/16)) for k in range(16)],.18,red,.04);[pipe([q+V((-.10,-.12,.50)),q+V((s_*.22-.03,-.34,.28)),q+V((s_*.32+.05,-.12,-.05))],.05,ivory,6) for s_ in(-1,1)]
 wv=C[8];rod(wv+F*(r-.05),wv+F*(r+.25),.09,brass,8);ring(wv+F*(r+.25),Y,.38,.07,(red,teal)[i%2],16,6)
done('P5_Pipes','GU_Body')
start();r_=rng(9)
for k,(e,r) in enumerate(PF):
 h=(2.2,4.4,1.7,2.2)[k];lat(e,Z,[(0,r*.8),(h*.4,r*.62),(h*.8,r*.8),(h,r*1.3),(h*1.04,.05)],spill,16,False,rep=2)
 for i in range(7):a=tau*i/7+k;d=polar(a);pipe([e+Z*h*.92,e+Z*(h*1.06)+d*.7,e+Z*(h*.92)+d*1.25,e+Z*(h*.55)+d*1.6],[r*.5,r*.42,r*.3,.03],spill if i%2 else foam,7)
 for i in range(8):a=r_.uniform(0,tau);ball(e+polar(a)*r_.uniform(.8,1.9)+Z*h*r_.uniform(.3,1.1),(.10,.10,.15),spill,6,4)
done('P5_FX_Fountains','GU_Body')
# 6 · Royal Flush
start();TY=4.45
def back(k,z0,z1,w0,w1):return [(-w0*k,z0),(w0*k,z0),(w1*k,z1-2.2),(w1*.92*k,z1-1.0),(w1*.55*k,z1-.35),(0,z1),(-w1*.55*k,z1-.35),(-w1*.92*k,z1-1.0),(-w1*k,z1-2.2)]
slab(V((0,TY+.15,0)),X,Z,F,back(1,3.1,15.2,2.7,3.5),.55,gold,.10);slab(V((0,TY-.18,0)),X,Z,F,back(.84,3.5,14.3,2.7,3.5),.20,velvet,.05);slab(V((0,TY+.46,0)),X,Z,F,back(.84,3.5,14.3,2.7,3.5),.12,purple,.03)
for s in(-1,1):
 lat(V((s*3.35,TY,0)),Z,[(3.1,.42),(3.4,.48),(3.7,.36),(11.4,.34),(11.7,.52),(12.0,.42)],gold,16);ball(V((s*3.35,TY,12.5)),.52,gold,16,10);ball(V((s*3.35,TY,13.1)),.20,purple,10,6)
 for z in(4.6,6.8,9):ring(V((s*3.35,TY,z)),Z,.38,.08,purple,16,6)
beam(V((0,2.4,3.3)),V((0,TY,3.6)),(3.6,.4),gold,.05);c=V((0,TY-.25,15.5));sticker(c+F*.12+Z*.1,F,1.7,1.7,crest,True);rod(c+Z*.1,c+Z*.1+F*.10,.95,gold,28,.03);sticker(c+Z*.1+Y*.75,Y,1.7,1.7,crest,True);rod(c+Z*.1+Y*.35,c+Z*.1+Y*.74,.95,gold,28,.03)
rod(V((3.3,TY,10.4)),V((3.95,TY,10.4)),.24,brass,14,.03);done('P6_Throne','GU_Body')
M=Matrix.Translation((3.93,TY,10.4));link('P6_Lever',LEV,'GU_Body',M);start();b=0
for i in range(13):z=-.18-.33*i;a=(X if i%2 else Y);pipe([Z*(z-.17+.24*cos(tau*q/8))+a*.115*sin(tau*q/8) for q in range(8)],.042,gold,5,True)
zb=-4.55;lat(Z*zb,-Z,[(-.12,.05),(0,.16),(.12,.15),(.30,.26),(.75,.40),(1.15,.36),(1.38,.18),(1.42,.02)],gold,18,True,lambda i,j:purple if j==3 else gold);put('P6_Chain','GU_Body',Matrix.Translation((5.18,TY,10.28)))
start();rod(-Z*2.4,Z*.1,1.25,porc,28,.1,1.75);ball(Z*.05,(2.45,2.30,.55),velvet,30,10);crown(2.15,36)
for i in range(4):a=tau*i/4+pi/4;d=polar(a);pipe([d*2.05+Z*.8,d*2.15+Z*2.6,d*1.3+Z*3.7,Z*3.75],[.22,.22,.20,.18],gold,10)
ball(Z*4.0,.42,gold,16,10);ball(Z*4.62,(.22,.22,.36),water_:=TN['spill'],12,8)
for i in range(7):a=tau*(i+.25)/7;ball(polar(a)*2.18+Z*.44,(.24,.24,.24),(red,teal,purple)[i%3],10,7)
put('P6_Crown','GU_Lid',LIDM@Matrix.Translation((0,-HINGE.y-.75,LZ+4.05))@turn(-OPEN,'X')@turn(-5,'Y'))
start()                                                   # ermine cape, open in front
def cape(u,v,o=0):s=2*u-1;a=s*radians(118);a=pi+a*(1.0);r=3.35+.38*max(0,v)**1.2+.16*sin(u*44)*v;x,y=r*sin(a),-r*cos(a);y=y*.86+.35;return V((x*(1+.0*v),min(y,3.75),6.35-4.9*v+.10*sin(u*44)*v))+V((sin(a),-cos(a),0))*o
sheet_grid(cape,54,10,purple,flip=False);sheet_grid(lambda u,v:cape(u,v,-.07),36,6,velvet,flip=True)
def trim(f,k,r,m=ermine):pts=[f(i/k) for i in range(k+1)];pipe(pts,r,m,8)
def furry(pts,r):
 b=len(G.vs);rows=[]
 for i,p in enumerate(pts):t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();u,v,w=frame(t);rows.append([p+(u*cos(tau*j/9)+v*sin(tau*j/9))*r*(1+.10*sin(i*2.1+j)) for j in range(9)])
 join(rows,ermine,9,True,True,False,None,True,3)
furry([cape(i/60,1.0) for i in range(61)],.34);furry([cape(0,i/12) for i in range(13)],.32);furry([cape(1,i/12) for i in range(13)],.32);furry([cape(i/44,-.02,.10) for i in range(45)],.46)
done('P6_Cape','GU_Body',Z*6.3)
start();CC=V((0,6.0,10.6))
for i,k in enumerate(('card10','cardJ','cardQ','cardK','cardA')):
 a=radians((i-2)*27);d=X*sin(a)+Z*cos(a);u=X*cos(a)-Z*sin(a);c=CC+d*7.0+Y*(.22*(2-i));slab(c,u,d,F,rect(3.9,5.0,.35,3),.14,gold,.03);b=len(G.vs);G.vs.extend([c+F*.076+u*x*3.72+d*y*4.8 for x,y in rect(1,1,.06,3)]);face(list(range(b,len(G.vs))),TN[k],[(x+.5,y+.5) for x,y in rect(1,1,.06,3)],False)
 b=len(G.vs);G.vs.extend([c+Y*.076-u*x*3.72+d*y*4.8 for x,y in rect(1,1,.06,3)]);face(list(range(b,len(G.vs))),TN['cistern'],[(x+.5,y+.5) for x,y in rect(1,1,.06,3)],False)
 beam(CC+d*.2+Y*(.22*(2-i)+.12),c-d*2.2+Y*.12,(.30,.10),gold,.02)
rod(CC+Y*.75,CC-Y*.75,.8,gold,24,.05);beam(CC-Y*.7,V((0,4.7,10.6)),(1.0,1.0),gold,.05);done('P6_Cards','GU_Body',CC)
# ═════════ extra pieces ═════════
# the whirlpool on the road. Radius 5 m at scale 1
def pooledge(R,rw,h,n,m):
 'a rim of old porcelain with a golden line: the clear edge'
 lat(O,Z,[(0,R+rw*1.05),(h*.55,R+rw),(h*.95,R+rw*.62),(h,R+rw*.30),(h*.85,R+rw*.02),(h*.35,R-rw*.10)],m,n,False,rep=12);ring(Z*h*.98,Z,R+rw*.46,rw*.115,gold,n,6);ring(Z*h*.30,Z,R+rw*1.02,rw*.09,purple,n,5)
def poolarms(R,h,n,k,w):
 'foam arms and a crest that lean with the current, all clockwise'
 for i in range(n):
  a0=tau*i/n;P_,Q_=[],[]
  for j in range(k+1):t=j/k;r=R*(.97-.80*t);a=a0+1.75*log(max(.17,.97-.80*t));P_.append(V((r*cos(a),r*sin(a),h*(.62-.50*t**.8)+.05)));Q_.append(w*(1-t)**.7+.03*R/5)
  pipe(P_,Q_,foam,7)
  a=a0-.02;q=V((R*.93*cos(a),R*.93*sin(a),h*.72));tdir=V((sin(a),-cos(a),0));lat(q-tdir*w*1.2,(tdir-V((cos(a),sin(a),0))*.30+Z*.12).normalized(),[(0,w*.8),(w*1.2,w*1.5),(w*3.2,w*1.0),(w*5.0,.02)],foam,9,True)      # an arrow head of foam, so the direction is clear
start();swirl(4.95,.34,.30,56,(1,.82,.64,.46,.28,.13),.05);poolarms(5.0,.55,5,14,.23);put('X_Whirl_Water',None,Matrix())
start();pooledge(5.0,.62,.42,64,porc);done('X_Whirl_Rim')
def plughole(r):
 lat(O,Z,[(.05,r*1.45),(.16,r*1.42),(.20,r*1.2),(.14,r*1.0),(.05,r*.98)],gold,32,False);lat(Z*.045,Z,[(0,r),(.001,.02)],hole,28,False)
 for i in range(3):a=pi*i/3;rod(polar(a)*r*1.05+Z*.13,polar(a)*-r*1.05+Z*.13,r*.075,chrome,7)
 ball(Z*.14,(r*.2,r*.2,r*.12),gold,12,6)
start();plughole(.62);done('X_Whirl_Hole')
start();swirl(17.9,.95,.85,96,(1,.88,.76,.64,.52,.40,.28,.16,.07),.14);poolarms(18.0,1.35,5,26,.62);poolarms(12.5,.85,5,18,.30)
put('X_Maelstrom_Water',None,Matrix())
start();pooledge(18.0,1.5,.85,120,porc);[ball(polar(tau*i/24)*18.7+Z*.88,(.34,.34,.24),purple if i%2 else gold,10,6) for i in range(24)];done('X_Maelstrom_Rim')
start();plughole(1.9);done('X_Maelstrom_Hole')
start();lat(O,Z,[(0,1.5),(.5,1.05),(2.0,.85),(5.0,.80),(6.6,1.0),(7.3,1.5),(7.5,.1)],spill,24,False,rep=4)
for i in range(9):a=tau*i/9;d=polar(a);pipe([Z*6.9+d*.6,Z*7.9+d*1.5,Z*7.3+d*2.6,Z*5.4+d*3.2],[.42,.40,.30,.04],spill if i%2 else foam,8);ball(d*1.7+Z*.35,(.75,.75,.55),foam,10,6)
for i in range(22):a=i*2.4;ball(polar(a)*(1.2+.1*i)+Z*(2+.27*i),(.13,.13,.2),spill,6,4)
done('X_Geyser')
