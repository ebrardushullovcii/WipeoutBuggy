# The grand opening: he straightens his flag, the first guests check out of every door, and the buggy is on its way
# PLACE 1 230
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13,3.0);hp=p-d*2.8-n*.9
M=flat(hp,-.06)@T(r=(0,0,yaw(V(cam)-V(hp))-68));put(hotel('Hotel_Open',9),M)
b=p+d*5.6-n*2.6;put(him('Build_Proud',24),Matrix.Translation(on(b))@T(r=(0,0,yaw(V(cam)-V(b))+16),s=BIG_))
G=guests((1,4,7,10));ran.seed(5);taken=[]
def guest(x,y,ang,k):q=M@V((x,y,0));put(G[k%4],Matrix.Translation(on(q))@T(r=(0,0,degrees(M.to_euler().z)+ang)))
# out of the door on his left side (+X), a bit of a queue, and round the corners
for i,(x,y,a) in enumerate(((2.25,.05,90),(3.35,-.35,80),(3.7,.75,100),(4.7,.1,86),(5.2,-1.1,70),(5.6,1.2,105),(6.7,.35,92),(7.0,-1.3,80),(.35,-4.3,20),(-.6,-5.2,60),(1.4,4.6,160),(3.0,5.3,120),(4.4,4.0,110))):guest(x,y,a,i)
KD=cast('surfer-crowd',['surfer-%s_LOD0'%k for k in LOOKS],'Run',(1,5,10,14),ART+'/surfers/crowd')
for i,(t,s,k) in enumerate(((7.5,4.6,'kip'),(9.5,2.9,'coco'),(11,5.4,'bo'),(9,-6.0,'luna'),(12,-4.2,'finn'),(14,1.4,'june'),(16,4.4,'kip'),(15,-2.0,'coco'),(19,0,'bo'),(18,-5.5,'june'),(21,3.0,'luna'),(3.2,5.6,'finn'))):
 q=p-d*t+n*s;put([KD[i%4][0]['surfer-%s_LOD0'%k]],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-12,12))))
c=p+d*4.7+n*4.7;buggy(c,yaw(V(hp)-V(c))+18);camera(cam,on(p-d*3.5,1.75)+n*.9,30);render()
