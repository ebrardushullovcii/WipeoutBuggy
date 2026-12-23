# The four new parts in their second places, as when the pinball machine or another weapon has the first one
# PLACE 2 262
A=weapon('tornado-drift');B_=weapon('bubble-blower');C=weapon('meteor-landing');E_=weapon('fire-trail');p,d,n=road(2,262);h=yaw(-d)
L=[(piece(A['Washer'],'Washer_Idle',1),T((.33,.04,.96),(0,0,180))),(piece(B_['Tuba'],'Tuba_Blow',10),T((-.80,.26,2.0),(0,0,180))),(piece(C['Rex'],'Rex_Wave',4),T((0,-1.06,1.035))),(piece(E_['HotSauce'],'Sauce_Idle',1),T((.56,1.835,.78)))]
buggy(p+n*1.9,h+180-38,0,0,L);buggy(p-n*1.9-d*.3,h+36,0,0,L)
camera(on(p+d*7.2,3.0),on(p,1.3),28);render()
