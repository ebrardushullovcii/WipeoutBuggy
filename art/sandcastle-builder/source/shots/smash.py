# Checking out: the buggy comes through the hotel, and he has to watch
# PLACE 1 230
p,d,n=road(PL[0],PL[1]);cam=on(p+d*12.5,2.4);hp=p-d*1.6+n*.5
M=flat(hp,-.06)@T(r=(0,0,yaw(V(cam)-V(hp))-14));put(hotel('Hotel_Break_Front',15,'open+rubble'),M)
q=M@V((.2,-3.7,0));buggy(q,degrees(M.to_euler().z)-3,-7,2,z=.75)
b=p+d*4.6-n*3.5;put(him('Build_Cry',28),Matrix.Translation(on(b))@T(r=(0,0,yaw(V(cam)-V(b))+34),s=BIG_))
G=take('small-surfer',['small-surfer_LOD0'],'Tumble',(5,9),'small-surfer',ART+'/more-enemies');R_=guests((1,5,8))
for i,(x,y,z,a) in enumerate(((3.6,-4.4,1.3,40),(-3.9,-2.6,1.9,200),(2.7,-1.0,3.5,90),(-2.2,-5.6,.8,300))):put(G[i%2],M@T((x,y,z),(40*i,25,a)))
for i,(t,s) in enumerate(((5.2,3.6),(3.4,5.2),(7.0,2.5),(1.5,-5.2),(2.0,6.3))):w=p+d*t+n*s;put(R_[i%3],Matrix.Translation(on(w))@T(r=(0,0,yaw(d)+U(-40,40))))
ran.seed(9);B_=B()
for i in range(46):r_=U(.07,.19);B_.box((r_*2,r_*1.6,r_*1.5),SOFT_,r_*.4,M@T((U(-3.6,3.6),U(-6.6,.5),U(.1,1)**2*3.4),(U(0,90),U(0,90),U(0,90))),1)
for i in range(260):r_=U(.02,.06);B_.ball(M@V((U(-3.4,3.4),U(-7.5,1),U(.2,4.6))),(r_,r_,r_),SOFT_,5,3)
sandy(B_.make('Sand'));camera(cam,on(p-d*3.0,1.95),29);render()
