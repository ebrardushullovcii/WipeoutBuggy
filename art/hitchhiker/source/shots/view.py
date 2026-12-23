# What the player sees: from the place of the game's camera behind the buggy, with one hanging on each side
# PLACE 1 210
import json;J=json.load(open(ROOT+'/places.json'))['cars']['hero-buggy'];HN=['surfer-hitchhiker_LOD0'];A_=cast('hitchhiker-coast',HN,'Hitch_Ride_A',(9,));B1=cast('hitchhiker-coast',HN,'Hitch_Ride_B',(4,15));surfers()
p,d,n=road(PL[0],PL[1],.2);k=J['size'];P_=[]
for i,x in enumerate(q for q in J['places'] if q['number'] in(1,2)):ms=(A_[0] if x['clip'][-1]=='A' else B1[i%2])[0].values();P_.append((list(ms),T(x['at'],(0,0,x['turn_z']))@Matrix.Scale(k,4)))
buggy(p,yaw(d),parts=P_);crowd(p+d*16,d,30,4.2,24,look=p);camera(on(p-d*6.6,3.45),on(p+d*8,1.6),21);render()
