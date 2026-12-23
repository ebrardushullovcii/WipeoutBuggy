# PLACE 1 230
# The buggy came past: his cardboard lies on the road. The other one hopes that nobody saw him look
CR=ART+'/surfers/crowd';p,d,n=road(PL[0],PL[1]);E_=1.1
def st(t,x,ang,m,k=1.0,lie=0,z=0):q=on(p-d*t+n*x,z);put(m,Matrix.Translation(q)@(tilt(q.x,q.y) if lie else I4)@T(r=(0,0,yaw(d)+ang),s=k))
def man(look,f,tough=0):
 m=list(cast('surfer-crowd',['surfer-%s_LOD0'%look],'Run',f,CR)[0].values())
 return m+(list(cast('tough-coast',['tough1_LOD0' if tough==1 else 'tough2-%s_LOD0'%look],'Run',f,NEW)[0].values()) if tough else [])
me=sneaks('Sneak_Caught',40);st(.5,-.1,6,me[:1],E_);st(.5,-.1,6,me[1:],E_,1,.07)      # he stands upright, the cardboard lies on the slope
st(3.4,-3.3,14,sneaks('Sneak_Freeze',48),E_)
st(9.5,1.9,0,sneaks('Sneak_Run',4),E_)
buggy(p-d*3.6+n*3.3,yaw((d*.93-n*.36).normalized()))
for i,(t,x,g) in enumerate(((6.4,-1.2,0),(7.2,-4.8,1),(8.4,-2.9,0),(10.2,-1.0,2),(11,-5.2,0),(11.6,3.4,0),(12.4,-3.2,1),(13.6,.6,0),(14.6,-1.8,0),(15,4.2,2),(16,-4.6,0),(17,1.8,0))):st(t,x,U(-9,9),man(LOOKS[(i*5+1)%6],1+(i*7)%18,g))
cam=on(p+d*7.3-n*.9,2.0);camera(cam,on(p-d*.9+n*.1,.80),32,None);render()
