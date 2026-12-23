# The popcorn cannon at level 5 on the roof: eight kernels a shot, and every one of them pops
# PLACE 1 230
W=weapon('popcorn-cannon');surfers([('Surfer_Swatted',f) for f in(1,5,9)]+[('Surfer_Blasted',f) for f in(1,4,7)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p+d*.4+n*.9;aim=on(p-d*6.2+n*.6,1.0)
def gun(M):
 global MUZ
 put(piece(W['Popcorn_Cart']),M);top=M@V((0,0,.36));t=toward(aim-(top+Z*.17),top);put(piece(W['Popcorn_Cob'],'Cob_Fire',4),t);MUZ=t@V((0,-.45,.175))
car(at,yaw(-d),(0,1.88,1.505),gun)
cam=on(p+d*6.4+n*3.0,4.0)
HIT=[(-6.2,.6),(-7.6,-1.9),(-8.4,2.9),(-10.2,-.4),(-9.6,-4.4),(-12.2,2.2),(-13.6,-3.0),(-11.6,5.2)]
for i,(a,s) in enumerate(HIT):
 q=on(p+d*a+n*s,1.05);u=(1,1,.62,1,.86,.74,.9,.5)[i]
 if u==1:
  put(piece(W['Pop_Burst'],'Pop_Burst',(7,5,9)[i%3]),Matrix.Translation(q)@T(r=(0,0,50*i),s=.95));stand(p+d*a+n*s,(('Surfer_Swatted',5),('Surfer_Blasted',4),('Surfer_Swatted',9))[i%3],look=at)
 for k,v in enumerate((u,) if u<1 else ()):put(piece(W['Kernel'],'Kernel_Fly',1+i%8),toward(q-MUZ,lob(MUZ,q,v,.5),1.35))
for i,(a,s,u) in enumerate(((-6.4,1.6,.12),(-9,2.6,.24),(-8,3.4,.36),(-7,4.2,.16),(-12,.5,.33),(-10,-2,.45),(-9,.5,.55),(-8,2,.68))):q=on(p+d*a+n*s,1.05);put(piece(W['Kernel'],'Kernel_Fly',1+i%8),toward(q-MUZ,lob(MUZ,q,u,.5),1.35))
for a,s,f in((-7.4,1.7,1),(-9.4,-1.2,1),(-10.9,.9,7)):stand(p+d*a+n*s,('Surfer_Swatted',f) if f<7 else ('Surfer_Blasted',7),look=at)
crowd(p-d*6.6,-d,170,8.5,30,keep=lambda q:all((q-(p+d*a+n*s)).xy.length>1.15 for a,s in HIT[:4]),look=tuple(at),bigs=.04)
camera(cam,on(p-d*4.2+n*.5,1.75),27);render()
