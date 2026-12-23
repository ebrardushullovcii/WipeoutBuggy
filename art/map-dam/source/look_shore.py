# The shore and the wet lake bed. Runs inside look.py. The lake stands at 10 m here, as from wave 7 on.
for k in range(1,5):data.objects['Lake preview %d'%k].hide_render=True
water=shader('Lake • jade preview',.22,.05,.12,.10);water.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.86
gx=np.arange(X0-60,X1+61,3.);gy=np.arange(-20,Y1+1,3.);n=len(gx);bed_=[[ht(x,y) for x in gx] for y in gy]
for k,LEVEL in enumerate(plan['levels'][:4],1):                          # jade water for each stage, clear at the edge, with a line of foam. Only for pictures
 b=Batch('up')
 def deep(z):
  d_=LEVEL-z;c=hexmix('9ff0d8','2fc0a8',min(1,max(0,d_)/1.6));c=c*(1-min(1,max(0,d_-1)/7))+rgb('0f7f8c')*min(1,max(0,d_-1)/7);return rgb('ffffff')*.7+c*.3 if d_<.22 else c
 b.v=[V((x,y,LEVEL)) for y in gy for x in gx];b.c=[deep(z) for r in bed_ for z in r];b.f=[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(gy)-1) for i in range(n-1) if min(bed_[j+r][i+q] for q in (0,1) for r in (0,1))<LEVEL+.1];b.sm=[True]*len(b.f);o=look('Lake • jade preview %d'%k,b,water,cams);o.hide_render=k!=1
p=Batch('up');b=Batch();w=Batch()
E=lambda x,y:hypot((x-10)/318,(y-255)/210);clear_=[(q[1],q[2],8) for q in plan['sites']]+[(q[0],q[1],17) for q in plan['cones']]+[(q[0],q[1],30) for q in plan['barges']]+[(*plan['bigplug'][:2],9),(*plan['plug'][:2],32),*[(q[1],q[2],15) for q in plan['landmarks']],(*plan['pond'],13),(*plan['wheel'],11)]
rd=np.array([k[:2] for q in plan['roads'] for k in q[::6]]+[k[:2] for k in plan['arrival'][::6]])
def free(x,y,r=9.):return np.hypot(rd[:,0]-x,rd[:,1]-y).min()>r and all(hypot(x-a,y-b_)>c for a,b_,c in clear_) and not(-80<x<16 and 90<y<162)
def spots(n,test,box=(-380,380,-40,336),r=9.):
 out=[];t=0
 while len(out)<n and t<n*400:
  t+=1;x,y=rng.uniform(*box[:2]),rng.uniform(*box[2:])
  if test(x,y,ht(x,y)) and free(x,y,r):out.append((x,y))
 return out
steep=lambda x,y:hypot(ht(x+1,y)-ht(x-1,y),ht(x,y+1)-ht(x,y-1))/2
for x,y in spots(300,lambda x,y,z:3.5<z<19.4 and steep(x,y)<.06 and min(ht(x+2.5*cos(q_),y+2.5*sin(q_)) for q_ in (0,1,2,3,4,5,6))>z-.03,r=7):puddle(x,y,rng.uniform(1.2,4.2),rng.uniform(.9,2.6),.06)
# weed lying in the direction the water left, mussel beds, wet stones, golden reeds along the old shore
kits=[]
for i in range(4):
 q=Batch()
 for j in range(16):
  a=rng.uniform(-.7,.7)+(pi if j%5==0 else 0);l=rng.uniform(.8,2.3);x,y=rng.gauss(0,.5),rng.gauss(0,.5);c=['6f9a2f','a7a43a','3f8a52','93503c'][(i+j)%4];wd=rng.uniform(.1,.22)
  q.rows([[V((x+l*t*cos(a)+.16*sin(t*7+j)-wd*sin(a)*f*(1-t*.8),y+l*t*sin(a)+.16*cos(t*6+j)+wd*cos(a)*f*(1-t*.8),.07+.20*sin(pi*t)+.02*j%.09)) for f in (-1,1)] for t in np.linspace(0,1,6)],c,True)
 q.save('Lake weed %d'%i,cloth);kits.append('Lake weed %d'%i)
for i in range(3):
 q=Batch()
 for j in range(26):r=rng.uniform(0,1)**.6*1.1;a=rng.uniform(0,tau);q.ball((r*cos(a),r*sin(a),.06),(.15,.11,.12),['2f4468','425a86','56719c','efe6cc'][j%7%4],5,3)
 q.save('Mussel bed %d'%i,enamel)
for i in range(4):
 q=Batch();c=['7d929b','93a7ac','63808c','a8b4b0'][i];q.ball((0,0,.12),(.9+.2*i,.7,.5),c,7,4);q.ball((.8,.35,.05),(.45,.4,.3),rgb(c)*1.1,6,3);q.ball((-.1,.05,.42),(.62+.1*i,.45,.24),'5fa044',7,3);q.save('Wet stones %d'%i,concrete)
for i in range(3):
 q=Batch()
 for j in range(18):
  a=rng.uniform(0,tau);r=rng.uniform(0,.55);h_=rng.uniform(1.1,2.3);x,y=r*cos(a),r*sin(a);lx,ly=rng.gauss(0,.28),rng.gauss(0,.28);c=rng.choice(['e8b84a','f3d071','c9973a','a9b04a']);q.add([V((x-.045,y,0)),V((x+.045,y,0)),V((x+lx*.5+.03,y+ly*.5,h_*.6)),V((x+lx*.5-.03,y+ly*.5,h_*.6)),V((x+lx,y+ly,h_))],[(0,1,2,3),(3,2,4)],c)
  if j%3==0:q.pole((x+lx*.8,y+ly*.8,h_*.82),(x+lx,y+ly,h_*1.02),.07,'8f5a2f',n=5)
 q.save('Reed_%02d_LOD0'%i,cloth)
def scatter(names,where,lo,hi,c=deco):
 for x,y in where:
  o=put(rng.choice(names),c,(x,y,ht(x,y)),rng.uniform(0,tau),rng.uniform(lo,hi));o['solid']=0
scatter(kits,spots(900,lambda x,y,z:2.8<z<19.8,r=7),.6,1.15);scatter(['Mussel bed %d'%i for i in range(3)],spots(380,lambda x,y,z:2.8<z<18.5,r=7),.8,1.6);scatter(['Wet stones %d'%i for i in range(4)],spots(300,lambda x,y,z:2.8<z<21,r=8),.5,1.5);scatter(['Reed_%02d_LOD0'%i for i in range(3)],spots(950,lambda x,y,z:20.2<z<21.8,r=8),.8,1.3)
# a jetty that used to stand in the water, boats that lie where they were tied up, buoys on their chains
def jetty(x0,y0,x1,y1,top):
 a_=V((x0,y0,0));d_=V((x1-x0,y1-y0,0));L=d_.length;d_.normalize();nn=V((-d_.y,d_.x,0));ang=atan2(d_.y,d_.x)
 for i in range(int(L/.62)):
  if i in (13,14,29):continue
  o=a_+d_*(i*.62+.3);w.box(o+V((0,0,top)),(.56,3.1,.16),rgb(rng.choice(['c99f6d','b08a62','d9b078']))*(1 if top>20.3 else .9),ang+rng.uniform(-.03,.03),.03)
 for i in range(int(L/4)+1):
  for f in (-1,1):
   o=a_+d_*(i*4)+nn*f*1.45;z=ht(o.x,o.y)
   for q in np.arange(z-.4,top+.9,.8):w.pole(o+V((0,0,q)),o+V((0,0,min(q+.8,top+.9))),.2,soaked('b08a62',q,.5),n=8)
   w.pole(o+V((0,0,top+.86)),o+V((0,0,top+1.)),.25,'ff7a2f' if i%2 else 'fff6e0',n=8)
jetty(-104,62,-116,86,21.1);jetty(-150,70,-166,98,21.1)
for x,y,a_,c,r in ((-110,92,.6,'ffc93a',.5),(-122,84,2.2,'e2562f',-.35),(-158,104,1.,'fff1d8',.3),(-172,92,2.7,'2f8fb0',-.5),(-96,150,.3,'e2562f',.4)):boat(b,x,y,a_,c,r,5.4)
def buoy(x,y,c,tilt):
 o=V((x,y,ht(x,y)+.7));m=Matrix.Rotation(tilt,3,'X')@Matrix.Rotation(x,3,'Z');pr=[(.0,-.9),(.75,-.55),(1.,0),(.75,.55),(.3,.95),(.22,2.1),(0,2.15)]
 b.rows([[o+m@V((r*cos(tau*i/14),r*sin(tau*i/14),z)) for i in range(14)] for r,z in pr],[rgb(c if j%2==0 or j>4 else 'fff6e0') for j in range(len(pr)) for i in range(14)],True,True);b.ball(o+m@V((0,0,2.3)),.26,'ffc93a',8,5)
 for i in range(14):q=V((x+1.1+i*.42,y+.5*sin(i*.7),0));b.box((q.x,q.y,ht(q.x,q.y)+.1),(.42,.2,.12),'8f4527',.4*cos(i*.7)+(pi/2 if i%2 else 0)*.2,.04)
for x,y,c,t in ((-104,102,'ff5a2f',1.1),(-134,132,'ff5a2f',-.95),(-84,176,'34b56a',1.2),(-100,186,'ff5a2f',.8),(28,176,'34b56a',-1.1)):buoy(x,y,c,t)
look('Shore • float things',b,enamel,deco);look('Shore • berth jetties',w,planks,deco);look('Lake bed puddles • float',p,glossy,deco)
