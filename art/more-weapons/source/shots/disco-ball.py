# The ball goes up, everybody stops to dance, and a tower breaker's secret comes out
# PLACE 1 160
W=weapon('disco-ball');DN=[('Surfer_Dance_Point',f) for f in(1,13,25,37)]+[('Surfer_Dance_Swim',f) for f in(1,13,25)]+[('Surfer_Dance_Twist',f) for f in(1,7,19)]
surfers(DN,big=(1,15));breakers([('Breaker_Ballet',f) for f in(33,47)])
p,d,n=road(PL[0],PL[1]);h=yaw(d);cp=on(p-d*1.0+n*.4)
stage=[m for m in piece(W['Podium'],'Dillo_Tuck',15) if 'RoofArms' in m.name or 'Base' in m.name]
buggy(cp,h-26,0,0,[(stage,spot(SPOTS_['Podium'][0]))])
M=Matrix.Translation(on(cp))@T(r=(0,0,h));db=piece(W['DiscoBall'],'Disco_Party',10);put([m for m in db if 'Beams' not in m.name],M@T((0,0,0)));put([m for m in db if 'Beams' in m.name],Matrix.Translation(on(cp,.03))@tilt(cp.x,cp.y)@T(r=(0,0,h-6)))
cam=on(cp+d*12.6+n*.5,3.0);bal=[(on(cp+d*4.6-n*3.3),33),(on(cp-d*3.6+n*5.2),47)]
for q,f in bal:put(ACTS['Breaker_Ballet',f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)-(129 if f==33 else 60)+(12 if f==33 else -15))))
pl=[q for q,_ in bal];cam=on(cp+d*12.6+n*.5,3.0)
for i in range(1400):
 a,r=U(0,tau),U(3.6,15);q=cp+V((cos(a)*r,sin(a)*r,0))
 if abs((q-p).dot(n))>7.6 or (q-cp).dot(d)>7.2 or any((q-w).xy.length<(2.3 if k<2 else 1.35) for k,w in enumerate(pl)):continue
 # keep the buggy and the ballet dancer in view
 e=(q-cp).dot(d);l=(q-cp).dot(n)
 if e>1.5 and abs(l)<2.1 or e>4.6 and -4.4<l<-1.4:continue
 if len(pl)>64:break
 pl.append(q);k=DN[len(pl)%len(DN)];put(ACTS[k],Matrix.Translation(on(q))@T(r=(0,0,(yaw(cam-q) if U(0,1)<.7 else yaw(cp-q))+U(-28,28))))
camera(cam,on(cp,3.15),25,-.3);render()
