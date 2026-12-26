# ---------- the ultimate wave gets out
start();q=random.Random(21)
BENT={22.5:(14.8,3.6),67.5:(17.5,4.2),112.5:(21.3,.4),157.5:(21.3,0),202.5:(21.3,0),247.5:(21.3,.5),292.5:(16.4,3.8),337.5:(13.6,3.0)}
for a,(h,o) in BENT.items():
 pts=[(RG+.16,11.0)]
 for i in range(1,11):t=i/10;pts.append((RG+.16+o*t*t*t*1.15,11+(h-11)*(t if o<1 else sin(t*pi/2)**.9)))
 rib(a,pts);box(P(a,RG+.36,11.7),(.8,.5,.2),blue,.05,(tn(a),Z,rd(a)))
collar(108,262,28)
fb=finish('HT_S3_Vessel_Frame_Burst',Z*G0,base)
start()
for bay in range(8):
 a0=22.5+45*bay;back=95<a0<250;N=7;hs=[]
 for i in range(N+1):
  hs.append((q.uniform(3.5,8.5) if back else q.uniform(.5,3.4))*(1 if i%2 else .55)+.4)
 for i in range(N):
  A0,A1=a0+45*i/N,a0+45*(i+1)/N;b=len(vs);h0,h1=hs[i],hs[i+1];vs.extend([P(A0,RG,G0),P(A1,RG,G0),P(A1,RG,G0+h1),P(A0,RG,G0+h0)])
  face([b,b+1,b+2,b+3],glass,[(i/N,0),((i+1)/N,0),((i+1)/N,h1/10),(i/N,h0/10)],False)
  sweep([P(A0,RG,G0+h0),P(A1,RG,G0+h1)],.075,foam,5)
 if back:
  for i in range(3):
   x=a0+rnd(4,38);w=rnd(4,8);b=len(vs);vs.extend([P(x,RG,21.2),P(x+w,RG,21.2),P(x+w*.4,RG,21.2-rnd(1.5,3.4))]);face([b,b+1,b+2][::-1],glass,[(0,1),(1,1),(.4,.6)],False)
# shards on the way out
for i in range(26):
 a=q.uniform(-100,100);r=q.uniform(12.5,19);z=q.uniform(8,20);d=V((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1))).normalized();u,v,w=frame(d);k=q.uniform(.5,1.3);p=P(a,r,z);b=len(vs)
 pts=[p+u*k,p+v*k*.6-u*k*.3,p-v*k*.5-u*k*.6];vs.extend(pts);face([b,b+1,b+2],glass,[(.2,0),(.3,1),(.15,.6)],False);sweep(pts,.045,foam,4,True)
sh=finish('HT_S3_Glass_Shards',Z*G0,base)
# rim ring torn open and slumped
start();rows=[];n=84;k=14
for i in range(n+1):
 t=i/n;a=66+318*t;e=min(1,min(t,1-t)*9);r=1.5*(.34+.66*e**.5)*(1+.05*sin(a*.9)*(1-e*.6));R=11.15+(1-e)**2*2.6;dz=-(1-e)**2*2.2
 rows.append([P(a,R+r*cos(tau*j/k),r*sin(tau*j/k)*(.75+.25*e)+dz) for j in range(k)][::-1])
join(rows,red,k,True,True,False,lambda i,j:ivory if (j+4)%24<8 else red)
M=Matrix.Translation((.7,0,18.55))@Matrix.Rotation(radians(17),4,'Y')@Matrix.Rotation(radians(-7),4,'X')
for i in range(len(vs)):vs[i]=M@vs[i]
b3=finish('HT_S3_Lifebuoy_Torn',Z*18.55,base)
# goggles knocked loose, strap snapped
g3=bpy.data.objects.new('HT_S3_Goggles_Loose',gog.data);S.collection.objects.link(g3);place(g3,GO,base);TRI[g3.name]=TRI[gog.name]
eyes('S3',1.8,1,(0,0),g3,'spiral');mood('S3',lambda x:1.15+.35*x,lambda x:-1.75+.15*x,lambda s:(3.7,-.22,.3) if s<0 else (3.4,.28,.5),g3)
start()
for s in(-1,1):
 pts=[];
 for i in range(13):t=i/12;a=s*(34+30*t);pts.append(P(a,11.3+4.6*t*t+.5*sin(t*7),EZ+(1.3 if s>0 else -.6)*t+1.0*sin(t*6+s)*t))
 b=len(vs)
 for p in pts:vs.extend([p-Z*.7,p+Z*.7])
 for i in range(12):
  for f in(1,-1):ids=[b+2*i,b+2*i+2,b+2*i+3,b+2*i+1];t=[(i/12,0),((i+1)/12,0),((i+1)/12,1),(i/12,1)];face(ids[::f],red if i%4 else ivory,t[::f])
sp=finish('HT_S3_Strap_Snapped',GO,g3)
piv=V((0,-11.9,EZ));g3.matrix_world=Matrix.Translation((.5,-1.3,-2.35))@Matrix.Translation(piv)@Matrix.Rotation(radians(-13),4,'Y')@Matrix.Rotation(radians(9),4,'X')@Matrix.Translation(-piv)@g3.matrix_world
bpy.context.view_layer.update()
# ---- flood: a ring wave rolling out through all four roads, plus falls over the deck
start();q=random.Random(5)
def amp(a):
 m=min(abs(((a+180)%360)-180),abs(((a)%360)-180));return (5.6+1.7*sin(radians(a*3+40))+.9*sin(radians(a*7+10)))*min(1,.13+max(0,(m-13)/28))
def R0(a):return 17.2+1.1*sin(radians(a*5+20))+.6*sin(radians(a*9))
PR=catmull([(-6.5,.35),(-4.4,.6),(-2.8,1.5),(-1.5,3.0),(-.5,4.3),(.55,5.0),(1.75,4.95),(2.6,4.25),(2.95,3.4),(2.35,3.75),(1.5,3.5),(.95,2.6),(1.05,1.4),(1.9,.6),(3.4,.4),(6.0,.32),(8.8,.22),(10.2,.0)],2)
NA=99;b=len(vs);np_=len(PR)
for i in range(NA+1):
 a=i*360/NA;A=amp(a)/5;ro=R0(a);edge=.9*sin(radians(a*11))+1.1*sin(radians(a*4+70))
 for j,p in enumerate(PR):
  t=max(0,(p.x-3)/7.2);h=p.y*A if p.y>.7 else p.y*(1 if p.x>2 else max(.6,A));x=p.x*(1 if p.x<3 else 1)*(.55+.45*min(1.2,A) if p.x<3 else 1)+edge*t
  if p.x>=3:x=p.x+edge*t
  vs.append(P(a+1.3*sin(j*.7),ro+x,max(.02 if j==np_-1 else .12,h)))
for i in range(NA):
 for j in range(np_-1):
  A_=b+i*np_+j;B=A_+np_;u=(i%20)/20
  face([A_,A_+1,B+1,B],wsurf,[(j/np_*.98,u),((j+1)/np_*.98,u),((j+1)/np_*.98,u+1/20),(j/np_*.98,u+1/20)])
def ringpts(j,off=0,dz=0,step=1):
 out=[]
 for i in range(0,NA,step):out.append(vs[b+i*np_+j]+rd(i*360/NA)*off+Z*dz)
 return out
lipj=max(range(np_),key=lambda j:PR[j].x if PR[j].y>3.2 else -9)
cr=ringpts(lipj);sweep(cr,[max(.09,.105*amp(i*360/NA)*(1+.35*sin(i*2.3))) for i in range(NA)],foam,6,True)
cr=ringpts(lipj-3,0,.06);sweep(cr,[max(.05,.05*amp(i*360/NA)*(1+.5*sin(i*1.7))) for i in range(NA)],foam,5,True)
sweep(ringpts(np_-1,-.2,.08),[.24+.1*sin(i*1.9) for i in range(NA)],foam,6,True)
sweep(ringpts(np_-4,0,.05),[.1+.07*sin(i*1.3) for i in range(NA)],foam,4,True)
for i in range(60):
 a=q.uniform(0,360);A=amp(a);r=R0(a)+q.uniform(1.6,4.8);z=q.uniform(.2,.9)*A*1.15*(1 if q.random()<.6 else .2)+.2;blob(P(a,r,z),q.uniform(.08,.1+.075*A),foam)
fl=finish('HT_S3_Flood_Ring',O,base)
start();q=random.Random(15)
# overflow falls
for a,w in((40,15),(68,8),(-46,16),(-78,9),(104,11),(-108,11),(140,12),(-142,12),(180,10),(15,5)):
 U=8
 path=catmull([(9.6,11.9),(11.0,12.0),(12.6,11.5),(13.9,9.9),(14.6,6.8),(15.0,3.0),(15.3,.3)],2);b=len(vs);n=len(path)
 for i in range(U+1):
  x=-1+2*i/U
  for j,p in enumerate(path):t=j/(n-1);vs.append(P(a+w*x*(1+.25*t)+1.2*sin(j*.5+a),p.x-.5*x*x+.22*sin(i*2.4+a)*t,p.y*(1) - .5*x*x*(1-t)+.0))
 for i in range(U):
  for j in range(n-1):
   A_=b+i*n+j;B=A_+n;t=[(i/U,j/(n-1)),((i+1)/U,j/(n-1)),((i+1)/U,(j+1)/(n-1)),(i/U,(j+1)/(n-1))];face([A_,A_+1,B+1,B],wjet,[t[0],t[3],t[2],t[1]])
 for i in range(0,U+1,2):
  sweep([vs[b+i*n+j]+rd(a)*.06 for j in range(n)],[(.1+.1*sin(i*2+j*.8))*(1.5 if i in(0,U) else .75)+.02 for j in range(n)],foam,4)
 for i in range(7):x=q.uniform(-1.2,1.2);blob(P(a+w*x,15.3+q.uniform(-.6,1.2),q.uniform(.4,2.0)),q.uniform(.35,.95),foam)
# what is left inside
arcs([(.01,12.1),(4,12.3),(8,11.9),(10.4,12.2)],0,360,40,wsurf,4,flip=True)
for i in range(18):a=q.uniform(0,360);r=q.uniform(2,10);blob(P(a,r,12.1),q.uniform(.25,.8),foam)
# central geyser collapsing outwards
for i in range(15):
 a=i*24+q.uniform(-8,8);L=q.uniform(5,11);h=q.uniform(4,10);r=q.uniform(.35,.8);pts=[P(a,2.5+L*t,12+h*(2.6*t-2.3*t*t)*1.3) for t in[k/11 for k in range(12)]]
 sweep(pts,[r*(1-(k/11)**1.6)**.8+.03 for k in range(12)],wjet if i%3 else foam,7)
 for k in range(2):blob(pts[-1]+V((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1.2))),q.uniform(.1,.34),foam)
sweep([V((0,0,11.5)),V((.2,0,15)),V((-.2,.1,18.5)),V((.1,0,20.5))],[2.6,1.9,1.5,.2],wjet,14)
for i in range(16):t=tau*i/16;ball(V((cos(t)*1.4,sin(t)*1.4,19.2+q.uniform(-1.2,1.2))),q.uniform(.4,.9),foam,8,5)
ff=finish('HT_S3_Flood_Falls',Z*G0,base)
# the mouths spit water too
start()
def spit():
 path=catmull([(-8.5,2.2),(-12.5,2.0),(-15,1.7),(-17.5,1.0),(-20,.5),(-23.5,.25)],2);U=8;b=len(vs);n=len(path)
 for i in range(U+1):
  x=-1+2*i/U
  for j,p in enumerate(path):t=j/(n-1);vs.append(V((x*(3.35+3.8*max(0,t-.3)**1.4*1.6),p.x+.7*x*x*t,max(.1,p.y*(1-.35*x*x)+.16*sin(i*2.2+j*.9)))))
 for i in range(U):
  for j in range(n-1):A_=b+i*n+j;B=A_+n;t0,t1=j/(n-1),(j+1)/(n-1);face([A_,A_+1,B+1,B],wjet,[(i/U,t0),(i/U,t1),((i+1)/U,t1),((i+1)/U,t0)])
 for i in range(0,U+1,2):sweep([vs[b+i*n+j]+Z*.05 for j in range(n)],[.09+.08*sin(i+j) for j in range(n)],foam,5)
 for i in range(16):x=q.uniform(-1,1);blob(V((x*6.5,-21.5-q.uniform(0,2.5),.25)),q.uniform(.2,.6),foam)
spit();k=mark();spit();spin(k,180)
fm=finish('HT_S3_Flood_Mouths',O,base)
d3=bpy.data.objects.new('HT_S3_Duck_Afloat',dk.data);S.collection.objects.link(d3);TRI[d3.name]=TRI[dk.name];place(d3,(0,0,0),base)
