# Boost: the flip-flop smacks, the sauce lands, and everything behind the buggy catches fire
# PLACE 1 230
W=weapon('fire-trail');surfers([('Surfer_HotFeet',f) for f in(1,3,5,7,9,11)]+[('Surfer_Blasted',f) for f in(1,7)],big=(1,15));LV=globals().get('BLUE') and 'Blue' or 'Orange'
p,d,n=road(PL[0],PL[1]);h=yaw(-d);tr=W['Trail'];fl=W['Flame'];rg=W['Flame_Rig']
bp=p+d*2.6-n*1.2;buggy(bp,h+8,-4,0,[(piece(W['HotSauce'],'Sauce_Slap',6),spot(SPOTS_['HotSauce'][0]))],z=.05)
way=lambda t:p+d*(4.4+2*t)+n*(-1.2-.5*sin(t*.42)+.05*t*t)
TL=[m for m in piece(tr) if LV in m.name][:1] or still([W['Trail_'+LV]],None,1,tr)
for t in range(0,8):
 a=way(t);e=way(t+.5)-way(t-.5);put(TL,Matrix.Translation(on(a,.03))@tilt(a.x,a.y)@T(r=(0,0,yaw(e)),s=(1,1.06,1)))
FM=[still([W['Flame_'+LV],rg],'Flame_Dance',f,rg) for f in(1,5,9,14,18,22)];cam=on(p+d*14.6+n*2.6,3.9)
ex=[(.8,.8,1.0),(1.4,-1.1,1.1),(2.2,.6,1.2),(3.0,-1.0,1.25),(3.7,.9,1.1),(4.6,-.4,1.2),(5.3,1.3,1.0),(.1,-.6,.85)]
for i,(t,s_,k) in enumerate(ex):q=on(way(t)+n*s_,.03);put(FM[i%6],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+U(-22,22)),s=k))
for i,(t,s_) in enumerate(((.6,-2.8),(1.7,-3.3),(2.9,-2.9),(4.2,-3.2),(.3,2.6),(5.5,-2.6),(2.2,-.9),(-.6,-3.6))):q=on(way(t)+n*s_,.05);put(ACTS['Surfer_HotFeet',(1,3,5,7,9,11)[i%6]],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+U(-35,35))))
crowd(p-d*5.5,-d,46,6.0,15,look=tuple(p),bigs=.08)
# exhaust fire, an effect in the game
b=B();b.mat='glow';M=Matrix.Translation(on(bp,.05))@tilt(bp.x,bp.y)@T(r=(0,0,h+8))@T(r=(-4,0,0))
with b.on(M):
 for s in(-1,1):
  for k,(l,r,c) in enumerate(((1.25,.17,'flame'),(.85,.11,'flamelt'))):b.tube([(s*.56,1.83,.79),(s*.56,1.83+l*.3,.80),(s*.56,1.83+l*.7,.84),(s*.56,1.83+l,.92)],[r*.8,r*1.15,r*.6,0],c,9,sm=2)
b.make('Exhaust')
camera(cam,on(p+d*5.2-n*.1,1.0),27);render()
