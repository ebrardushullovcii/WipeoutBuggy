# The flip-flop launcher at level 5: three flip-flops, and each jumps on to the next surfer five times
# PLACE 1 230
W=weapon('flip-flop-launcher');surfers([('Surfer_Swatted',f) for f in(1,5,9)]+[('Surfer_Blasted',1)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p+d*2+n*1.2;first=on(p-d*5.6+n*1.8,1.3)
def gun(M):
 global HAND
 put(piece(W['Shoe_Box']),M);t=toward((lambda v:V((v.x,v.y,0)))(first-M.translation),M.translation);put(piece(W['Centipede'],'Pede_Throw',5),t);HAND=t@V((0,-.35,.70))
car(at,yaw(-d),(-1.08,1.31,1.34),gun);cam=on(p+d*6.8-n*2.0,3.9);HOPS=[]
CH=[[(-5.6,1.8),(-7.4,.1),(-9.2,2.0),(-8.4,4.6)],[(-6.4,-2.2),(-8.6,-3.6),(-10.4,-1.4)],[(-7.0,5.6)]]
for c,ch in enumerate(CH):
 P=[HAND]+[on(p+d*a+n*s,1.35) for a,s in ch];last=len(P)-1
 for i,q in enumerate(P[1:],1):
  HOPS.append(q)
  if i<last or c==1:stand(q,(('Surfer_Swatted',1),('Surfer_Swatted',5),('Surfer_Swatted',9),('Surfer_Blasted',1))[(i+c)%4],look=at);put(piece(W['Slap_Star'],'Slap_Hit',(8,6,4)[min(i-1,2)]),Matrix.Translation(q+Z*.3)@T(r=(0,0,yaw(cam-q)),s=1.1))
 for i in range(last):
  if i==last-1 or (c==0 and i==0):
   u=.55 if c!=2 else .35;a_,b_=P[i],P[i+1];s=b_-a_
   for j in range(1 if i<last-1 else 3):v=u-.10*j;q=lob(a_,b_,v,.35 if i else .5);put(piece(W['FlipFlop_%d'%(1+(c+0)%4)]),toward(s,q)@T(r=(200*v*3,20,0),s=(1.35,1.0,.8)[j]))
crowd(p-d*6,-d,170,8.5,30,keep=lambda q:all((q-h).xy.length>1.25 for h in HOPS),look=tuple(at),bigs=.04)
camera(cam,on(p-d*4.2+n*.5,1.7),26);render()
