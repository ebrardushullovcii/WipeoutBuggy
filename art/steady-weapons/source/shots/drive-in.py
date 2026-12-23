# Drive-in: a cinema screen stands up behind the crowd, and everybody sits down for a film. The others still get flip-flops full of popcorn
# PLACE 1 230
MORE_ACTIONS=[ART+'/small-surprises/lunch-break/lunch-break.blend']
W=weapon('drive-in');X_=weapon('popcorn-cannon');surfers([('Lunch_Sit',f) for f in(20,24)]+[('Lunch_Chew',f) for f in(1,7)]+[('Surfer_Swatted',1),('Surfer_Blasted',4)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p-d*.2+n*1.7;scr=on(p-d*15.0-n*3.4);aim=on(p-d*6.2+n*4.8,1.0)
def gun(M):
 global HND
 put(piece(W['Drive_Cart']),M);top=M@V((0,0,.168));w=aim-top;w.z=0;t=toward(w,top);put(piece(W['Drive_Crew'],'Crew_Throw',5),t);HND=t@V((0,-.3,.6))
car(at,yaw(-d),(0,1.88,1.505),gun);cam=on(p+d*7.4-n*.6,4.3);look=on(p-d*3-n*1.0)
put(piece(W['Drive_Screen'],'Screen_Film',30),Matrix.Translation(scr)@T(r=(0,0,yaw(on(p+d*4)-scr))))
f=(on(p+d*4)-scr);f.z=0;f.normalize();s=V((-f.y,f.x,0));SEATS=[]
for r in range(4):
 for k in range(7):q=scr+f*(3.4+1.55*r+ran.uniform(-.2,.2))+s*((k-3)*1.25+(r%2)*.6+ran.uniform(-.2,.2));SEATS.append(q);stand(q,(('Lunch_Chew',1),('Lunch_Chew',7),('Lunch_Sit',24),('Lunch_Sit',20))[(r+k)%4],look=scr)
HIT=[(-6.2,4.8),(-8.0,5.6),(-9.6,4.6)]
for i,(a,b) in enumerate(HIT):
 q=on(p+d*a+n*b);stand(on(q,.25 if i<2 else 0),(('Surfer_Swatted',1),('Surfer_Blasted',4),('Surfer_Swatted',1))[i],look=at)
 if i<2:put(piece(X_['Pop_Burst'],'Pop_Burst',(6,9)[i]),Matrix.Translation(on(q,1.2))@T(s=1.35))
for i,(q,u) in enumerate(((chest(on(p+d*HIT[0][0]+n*HIT[0][1])),.55),)):put(piece(W['Corn_Flop_1']),Matrix.Translation(lob(HND,q,u,.5))@T(r=(8,0,40),s=1.35))
put(piece(W['Corn_Flop_2']),Matrix.Translation(on(p-d*8.9+n*5.1,1.9))@T(r=(-8,0,120),s=1.35))
crowd(p-d*7,-d,170,9.5,26,keep=lambda q:all((q-x).xy.length>1.0 for x in SEATS) and (q-scr).dot(f)>10.2 and (q-scr).dot(s)*1 >-99 and (q-p).dot(n)>1.2,look=tuple(at),bigs=.04)
camera(cam,on(p-d*5-n*.5,1.55),27);render()
