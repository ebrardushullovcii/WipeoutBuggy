# Sole Mates: where a flip-flop ends its trip, the left one and the right one finally find each other
# PLACE 1 230
W=weapon('flip-flop-launcher');surfers([('Surfer_Swatted',f) for f in(1,5,9)]+[('Surfer_Aww',f) for f in(6,13,30)]+[('Surfer_Spooked',5)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p+d*1.4+n*2.0;pair=on(p-d*4.2-n*1.5)
def gun(M):
 global HAND
 put(piece(W['Mates_Box']),M);t=toward((lambda v:V((v.x,v.y,0)))(pair-M.translation),M.translation);put(piece(W['Mates_Centipede'],'MatesPede_Idle',9),t)
car(at,yaw(-d),(-1.08,1.31,1.34),gun);cam=on(p+d*6.2+n*.2,3.7)
F_=flat_yaw(cam-pair);put(piece(W['Sole_Mates'],'Mates_Clap',12),Matrix.Translation(pair)@F_@T(s=.8))
S1=(F_@V((1,0,0)));S2=(F_@V((0,-1,0)))
for a,b,k in((0,0,('Surfer_Spooked',5)),(.05,.95,('Surfer_Swatted',1)),(-.1,-.95,('Surfer_Spooked',5))):stand(pair+S1*a+S2*b,k,look=at)
crowd(p-d*5.6,-d,170,9,30,keep=lambda q:(q-pair).xy.length>2.9,look=tuple(at),bigs=.04)
for i,(a,s) in enumerate(((-2.6,-4.2),(-3.4,-5.2),(-5.4,-4.6),(-3.0,2.6))):stand(p+d*a+n*s,('Surfer_Aww',(6,13,30)[i%3]),look=pair)
camera(cam,on(p-d*4.4+n*.4,1.65),27);render()
