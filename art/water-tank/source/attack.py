# the critical tank under siege, buggy ploughing its personal wave through the crowd
rq=random.Random(77);U_=rq.uniform
show(2);look_=-14;gog.rotation_euler.z=radians(look_);baylights()
CAMS+=[(-20,-62,2,0,22),(-20,-62,38,-6,9)];plant(900,(-10,-50,70))
kids=poses('surfer',[1,4,7,10,13,16,19]);boss=poses('tower-breaker',[1,6,12,18,24])
def actor(x,y,z=0,b=False,face_=None,tilt=(0,0),s=1):
 # rigs face -Y. face_: yaw in degrees, default looks at the tank
 yaw=degrees(atan2(-x,y))+U_(-14,14) if face_ is None else face_
 for me in rq.choice(boss if b else kids):
  o=bpy.data.objects.new('Surfer',me);S.collection.objects.link(o);o.location=(x,y,z);o.scale=(s*U_(.95,1.08),)*3;o.rotation_euler=(radians(tilt[0]),radians(tilt[1]),radians(yaw))
BX,BY,BA=-9.5,-34.5,64       # buggy: heading to +X, slightly to the camera
hd=V((sin(radians(BA)),-cos(radians(BA)),0));sd_=Z.cross(hd)
buggy(BX,BY,BA,.05,-3,3)
def near_buggy(x,y):
 p=V((x-BX,y-BY,0));c=V((-25,-61,0));w=V((BX,BY,0))-c;k_=V((x,y,0))-c;t_=max(0,min(1,k_.dot(w)/w.length_squared));return (-6<p.dot(hd)<13.5 and abs(p.dot(sd_))<5.2) or (k_-w*t_).length<4.2
placed=[]
def ok(x,y,m):
 if near_buggy(x,y):return False
 for a,b,c in placed:
  if hypot(a-x,b-y)<m+c:return False
 return True
def tryput(x,y,b=False):
 m=1.35 if b else .72
 if ok(x,y,m):placed.append((x,y,m));actor(x,y,0,b);return True
# front row hammering the walls and pipes
for a in list(range(-75,-29,7))+list(range(31,80,7)):r=15.2+U_(-.3,.5);tryput(sin(radians(a))*r,-cos(radians(a))*r,rq.random()<.3)
# columns on the front, left and right roads
for i in range(420):
 k=rq.random()
 if k<.5:x,y=U_(-15,21),-U_(17,42)
 elif k<.75:x,y=-U_(17,46),U_(-15,3)
 else:x,y=U_(17,46),U_(-19,3)
 if hypot(x,y)<16.5 or (abs(x)<4.2 and y>-24) or (y<-29 and x<-13):continue
 tryput(x,y,rq.random()<.13)
# ---- personal wave: a curling bow wave with riders and wipeouts
start();q=random.Random(3)
W0=V((BX,BY,0))+hd*4.6
PW=catmull([(-3.0,.05),(-2.1,.4),(-1.2,1.2),(-.5,2.2),(.15,2.9),(.85,3.05),(1.5,2.65),(1.75,2.1),(1.3,2.25),(.8,1.95),(.6,1.25),(.8,.55),(1.5,.18),(2.9,.02)],3)
NW=34;n=len(PW);b=len(vs)
for i in range(NW+1):
 t=-1+2*i/NW;A=(1-abs(t)**2.4)**.7*(1+.12*sin(i*1.7))+.03
 for p in PW:vs.append(W0+sd_*(t*6.3)+hd*(p.x*(.5+.5*A)-3.2*t*t)+Z*(p.y*A*1.12+.02))
for i in range(NW):
 for j in range(n-1):A_=b+i*n+j;B=A_+n;u=(i%17)/17;face([A_,B,B+1,A_+1],wsurf,[(j/n,u),(j/n,u+1/17),((j+1)/n,u+1/17),((j+1)/n,u)])
lj=max(range(n),key=lambda j:PW[j].x if PW[j].y>2 else -9)
sweep([vs[b+i*n+lj] for i in range(NW+1)],[.1+.2*sin(pi*i/NW)*(1+.4*sin(i*2.1)) for i in range(NW+1)],foam,7)
sweep([vs[b+i*n+lj-5]+Z*.03 for i in range(NW+1)],[.03+.09*sin(pi*i/NW) for i in range(NW+1)],foam,5)
for i in range(200):
 t=q.uniform(-1,1);p=W0+sd_*t*6.3+hd*(q.uniform(1.2,3.4)-3.2*t*t)+Z*q.uniform(.05,2.9)*(1-t*t);blob(p,q.uniform(.04,.17),foam)
for s in(-1,1):
 for k in range(9):
  t0=k/9;o_=V((BX,BY,0))+sd_*s*(1.3+.5*t0)-hd*(1.2+3*t0);d_=(sd_*s*q.uniform(.6,1.2)-hd*q.uniform(.4,1.1));L=q.uniform(1.2,2.6);h=q.uniform(.9,2.1)
  sweep([o_+d_*L*j/7+Z*(h*(j/7)*(2.3-2.2*j/7)+.1) for j in range(8)],[.2*(1-j/7)**.7+.02 for j in range(8)],wjet if k%2 else foam,6)
splat(V((BX,BY,0))-hd*3.5,2.4,q,wsurf,24,.03);splat(V((BX,BY,0)),3.0,q,wsurf,24,.032);splat(V((BX,BY,0))-hd*6.5,1.5,q,wsurf,24,.03)
finish('Personal wave')
# thrown surfers
for along,side_,z,bs,tl in[(6.2,-2.6,4.6,False,(70,20)),(8.6,1.0,6.6,False,(120,-30)),(8.4,3.6,4.4,False,(50,-40)),(10.8,-1.9,5.4,False,(95,60)),(10.4,-4.6,3.0,True,(48,25)),(5.2,1.6,7.4,False,(-60,30)),(12.8,2.6,4.2,True,(65,10)),(7.0,-5.4,2.4,False,(80,-50)),(12.6,-.2,7.6,False,(150,20))]:
 p=V((BX,BY,0))+hd*along+sd_*side_;actor(p.x,p.y,z,bs,U_(0,360),tl)
# one friend helps from the right
cannon(35,-9,-30,-14,-28)
camera((-25,-63,7.0),(2.2,-6,9.4),32.5)
