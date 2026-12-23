# Three of them on the buggy, in the places from ../places.json, and a fourth who is still waiting. Seen from a little beside the game's camera
# PLACE 1 210
import json;J=json.load(open(ROOT+'/places.json'))['cars']['hero-buggy'];HN=['surfer-hitchhiker_LOD0'];A_=cast('hitchhiker-coast',HN,'Hitch_Ride_A',(9,));B1=cast('hitchhiker-coast',HN,'Hitch_Ride_B',(4,15));W_=cast('hitchhiker-coast',HN,'Hitch_Wave',(7,));surfers()
p,d,n=road(PL[0],PL[1],.2);k=J['size'];P_=[]
for i,x in enumerate(q for q in J["places"] if q['number'] in(1,2,5)):ms=(A_[0] if x['clip'][-1]=='A' else B1[i%2])[0].values();P_.append((list(ms),T(x['at'],(0,0,x['turn_z']))@Matrix.Scale(k,4)))
buggy(p,yaw(d),parts=P_)
r=p+d*9+n*3.4;put(W_[0][0].values(),Matrix.Translation(on(r))@T(r=(0,0,yaw(p-r)+8),s=1.1))
crowd(p+d*17,d,26,4.2,22,look=p);camera(on(p-d*7.4+n*2.9,2.9),on(p+d*2.2+n*.1,1.55),30);render()
