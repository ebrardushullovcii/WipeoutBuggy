# Movie Night: a tub of popcorn drops into the thickest crowd, nine surfers sit down and eat, and then it pops
# PLACE 1 230
MORE_ACTIONS=[ART+'/small-surprises/lunch-break/lunch-break.blend']
W=weapon('popcorn-cannon');surfers([('Lunch_Sit',f) for f in(20,24)]+[('Lunch_Chew',f) for f in(1,7)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p-d*.3+n*2.1;tub=on(p-d*5.8-n*1.3);aim=on(p-d*8+n*3.4,1.0)
def gun(M):
 global MUZ
 put(piece(W['Movie_Cart']),M);top=M@V((0,0,.36));t=toward(aim-(top+Z*.17),top);put(piece(W['Movie_Cob'],'MovieCob_Fire',4),t);MUZ=t@V((0,-.45,.175))
car(at,yaw(-d),(0,1.88,1.505),gun);cam=on(p+d*6.4-n*1.0,4.0)
put(piece(W['Movie_Tub'],'Tub_Wait',5),Matrix.Translation(tub)@T(r=(0,0,yaw(cam-tub)),s=.85))
for i in range(9):
 a=radians(40*i+8)
 if (V((cos(a),sin(a),0))).dot((cam-tub).normalized())>.86:continue
 r=1.62+(i%2)*.45;q=tub+V((cos(a),sin(a),0))*r;stand(q,(('Lunch_Chew',1),('Lunch_Chew',7),('Lunch_Sit',24))[i%3],look=tub)
for i,(a,s,u) in enumerate(((-8,3.4,.15),(-9,2,.55),(-10,4.6,.45),(-11,3.2,.7),(-8.6,5,.62))):q=on(p+d*a+n*s,1.05);put(piece(W['Kernel'],'Kernel_Fly',1+i%8),toward(q-MUZ,lob(MUZ,q,u,.5),1.35))
for a,s,f in((-8,3.6,5),(-9.6,1.9,8)):put(piece(W['Pop_Burst'],'Pop_Burst',f),Matrix.Translation(on(p+d*a+n*s,1.1))@T(s=.95))
crowd(p-d*6,-d,170,9,30,keep=lambda q:(q-tub).xy.length>3.4,look=tuple(at),bigs=.04)
camera(cam,on(p-d*4.4+n*.1,1.75),27);render()
