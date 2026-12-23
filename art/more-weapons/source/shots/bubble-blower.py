# The puffer plays, the surfers leave
# PLACE 3 170
W=weapon('bubble-blower');surfers([('Surfer_Bubble',f) for f in(1,13,25,37)]+[('Surfer_Dropped',4)],big=(1,15));SP=SPOTS_['Tuba'][0]
p,d,n=road(PL[0],PL[1]);rt=W['Bubble'];fl=[(piece(rt,'Bubble_Float',f),V((0,0,RB_))) for f in(1,13,25,37)];pop=piece(rt,'Bubble_Pop',5)
bp=p+d*7.9+n*1.9;ba=yaw(-n*.86+d*.5);BM=buggy(bp,ba,0,0,[([m for m in piece(W['Tuba'],'Tuba_Blow',16) if 'RoofArms' not in m.name],spot(SP))])
def bub(q,i,s=1,turn=0):
 M=Matrix.Translation(q)@T(r=(0,0,yaw(d)+turn),s=s);put(fl[i%4][0],M@Matrix.Translation((0,0,-RB_)));put(ACTS['Surfer_Bubble',(1,13,25,37)[i%4]],M@T(r=(0,0,(-12,20,-25,8)[i%4])))
for i,(a,s_,z,t) in enumerate(((0.6,1.7,4.0,-14),(-6,-8.0,4.6,16),(-3.5,2.0,5.6,5),(-1.6,-1.6,6.6,-20),(-7,-6.0,6.9,20),(-6,6.8,5.4,-8),(-13,1.0,9.4,0))):bub(on(p+d*a+n*s_,z),i,1,t)
q=on(p+d*3.6-n*4.6,3.5);put(pop,Matrix.Translation(q)@T(r=(0,0,yaw(d)))@Matrix.Translation((0,0,-RB_)));put(ACTS['Surfer_Dropped',4],Matrix.Translation(q)@T((0,0,-.5),(0,0,yaw(d)-20)))
for q,r,s in((on(bp-d*1.5-n*2.2,3.3),20,.34),(on(bp-d*2.6-n*.9,4.3),-30,.5),(on(bp-d*.4-n*2.9,2.7),50,.2)):put(fl[1][0][:1],Matrix.Translation(q)@T(r=(0,0,yaw(d)+r),s=s)@Matrix.Translation((0,0,-RB_)))
crowd(p-d*3.5,-d,60,6.2,19,look=tuple(p+d*4),bigs=.07)
camera(on(p+d*15.3-n*.2,2.5),on(p+d*3,2.7)-n*.3,28);render()
