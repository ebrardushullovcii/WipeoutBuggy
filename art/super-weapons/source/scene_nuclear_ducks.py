# Five ducks at once: two just gone off, one about to, two still on their way. Road 2. Run by shot.py
ND=ROOT_+'/nuclear-ducks.blend';stretch(int(os.getenv('RD','2')),int(os.getenv('I0','300')),look=(14,2.4,2.0),up=5.9)
place(still(ND,'BathTub_Mesh','BathTub_Fire',9),CM@Matrix.Translation((-1.04,1.06,1.31))@Matrix.Rotation(pi,4,'Z'));q=random.Random(5);HERO=[];HOLES=[]
def duck_at(m,s_,z,clip,f,yaw=0,bub=False):
 p=road(m,s_)[0];M=facing(p+Z*z,CAM,yaw=yaw);place(still(ND,'BathDuck_Mesh',clip,f),M);HERO.append((p+Z*(z+1.6),2.2))
 if bub:place(still(ND,'BathDuck_Bubble',clip,f),M)
def boom_at(m,s_,f,yaw=0):p=road(m,s_)[0];place(still(ND,'FoamDuck_Mesh','FoamDuck_Boom',f),facing(p,CAM,yaw=yaw));HERO.append((p+Z*4,3.4));HOLES.append((m,s_,7.2))
boom_at(24,-6.5,9,14);boom_at(47,-1.0,17,-4);duck_at(15,4.6,0,'Duck_Fuse',34,-14);HOLES.append((15,4.6,2.4));duck_at(25,7.2,5.6,'Duck_Float',5,-22,True);duck_at(11.5,-6.2,3.6,'Duck_Float',30,16,True)
for m,s_,n in((24,-6.5,11),(47,-1,8)):   # clean surfers leave in every direction
 for i in range(n):
  a=tau*i/n+q.uniform(-.2,.2);r_=q.uniform(5.2,8.6);h=q.uniform(2.6,6.4);p=road(m+r_*cos(a)*.8,s_+r_*sin(a))[0]+Z*h
  if hides(p,[HERO[0]],-.6):continue
  kid(facing(p,CAM,yaw=q.uniform(-60,60),roll=q.uniform(-25,25)),'Surfer_Shampoo',1+q.randrange(24),'Extra_Shampoo')
crowd(190,HOLES,HERO[2:3],near=8,far=64)
views('nuclear-ducks')
