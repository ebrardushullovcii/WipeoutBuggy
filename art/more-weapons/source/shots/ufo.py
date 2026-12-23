# One surfer, one try. It never holds
# PLACE 2 262
W=weapon('ufo');surfers([('Surfer_Clawed',f) for f in(1,7,13)]+[('Surfer_Dropped',4),('Surfer_Dropped',10)],big=(1,15));breakers([('Breaker_Clawed',7)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*2.6+n*3.7);h=yaw(-d);cam=on(p+d*12.2-n*.4,5.0);R_=W['UFO']
buggy(bp,h-9,0,0,[([m for m in piece(W['Arcade'],'Arcade_Idle',9)],spot(SPOTS_['Arcade'][0]))])
def fly(q,clipname,f,a=0,tilt_=(0,0)):M=Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+a))@T(r=(tilt_[0],tilt_[1],0));put(piece(R_,clipname,f),M);return M
def hang(M,k,f,low=0,a=0):q=(M@V((0,0,-.66-low)));put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+a)))
# close by, one hanging in the claw
q=on(p+d*5.4-n*1.9,4.75);M=fly(q,'UFO_Carry',7,6);hang(M,'Surfer_Clawed',7,.05,-12)
# the drop: open claw, stunned alien, surfer on his way down onto the others
q=on(p-d*3.6-n*6.2,6.6);M=fly(q,'UFO_Drop',10,-6);v=on(p-d*3.6-n*6.2,2.7);put(ACTS['Surfer_Dropped',4],Matrix.Translation(v)@T(r=(18,20,yaw(cam-v)+10)))
# and the one that is simply too heavy
bq=on(p-d*2.2+n*2.3);put(ACTS['Breaker_Clawed',7],Matrix.Translation(bq)@T(r=(0,0,yaw(cam-bq)+16)));M=fly(bq+Z*(2.72+.66+1.1),'UFO_Grab',19,-14,(5,-9))
q=on(p-d*13+n*4,8.6);M=fly(q,'UFO_Hover',20)
crowd(p-d*3.2,-d,70,6.8,20,keep=lambda w:(w-bq).xy.length>2.4,look=tuple(on(p-d*2,4)),bigs=.05)
camera(cam,on(p-d*1.0,3.3),25);render()
