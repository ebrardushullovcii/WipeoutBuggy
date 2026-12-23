# He is on page two. The arms can manage without him
# PLACE 3 100
W=weapon('giant-octopus');surfers([('Surfer_Swatted',f) for f in(1,7,13,19)]+[('Surfer_Blasted',4)],big=(1,15));breakers([('Breaker_Swatted',f) for f in(9,)])
p,d,n=road(PL[0],PL[1]);u=-d;sd=V((u.y,-u.x,0));bp=on(p);SQ=SPOTS_['Octopus'][0]
BM=buggy(bp,yaw(u)+10,0,0,[(piece(W['Octopus'],'Octopus_Swat',12),spot(SQ))]);base=BM@spot(SQ)@V((0,.08,.25));cam=on(bp-u*4.9+sd*.35,3.35)
def arm(dx,clipname,f,s=1.0):
 v=(u*dx[0]+sd*dx[1]).normalized();g=on(base+v*9*s);h=base.z-g.z;M=Matrix.Translation(base)@T(r=(0,0,yaw(v)))@T(r=(-degrees((2.4*s-h)/(9*s)),0,0),s=s);put(piece(W['OctoArm'],clipname,f),M);return g
g1=arm((.50,-.87),'Arm_Swat',14,1.0);g2=arm((.36,.93),'Arm_Swat',8,1.0);g3=arm((.80,.60),'Arm_Swat',13,1.15);g4=arm((.80,-.60),'Arm_Hover',13,1.15)
def flat(q,f):put(ACTS['Surfer_Swatted',f],Matrix.Translation(on(q,.02))@tilt(q.x,q.y)@T(r=(0,0,U(0,360))))
def flat_(q,f,a):put(ACTS['Surfer_Swatted',f],Matrix.Translation(on(q,.02))@tilt(q.x,q.y)@T(r=(0,0,yaw(cam-q)+a)))
fl=[(bp-u*.6-sd*2.7,1,35),(g1-u*2.6+sd*1.6,7,-40),(bp-u*.2+sd*2.6,13,150),(g3+u*2.4-sd*2,7,20),(bp+u*2.6-sd*3.4,19,-20)]
for q,f,a in fl:flat_(q,f,a)
for k in range(2):put(ACTS['Surfer_Swatted',(1,13)[k]],Matrix.Translation(on(g1+sd*(-.8+1.5*k),-.10))@T(r=(0,0,70*k)))
bq=on(bp+u*3.4+sd*4.9,.0);put(ACTS['Breaker_Swatted',9],Matrix.Translation(bq)@T(r=(0,0,yaw(cam-bq)+150)))
for q,z in((g3-sd*1.8,2.3),(g3+sd*2.2,1.7),(g3+u*1.2,3.0)):q=on(q,z);put(ACTS['Surfer_Blasted',4],Matrix.Translation(q)@T(r=(U(-40,40),U(-40,40),yaw(cam-q)+U(-60,60))))
busy=[g1,g3]
crowd(bp+u*6.5,u,64,6.8,20,keep=lambda q:all((q-g).xy.length>2.7 for g in busy),look=tuple(bp),bigs=.07)
crowd(bp+u*3.0,u,14,8.4,5,keep=lambda q:abs((q-bp).dot(sd))>4.6 and all((q-g).xy.length>2.9 for g in busy) and all((q-w[0]).xy.length>1.5 for w in fl) and (q-bq).xy.length>2.2,look=tuple(bp),bigs=0)
camera(cam,on(bp,2.42)+sd*.0,22);render()
