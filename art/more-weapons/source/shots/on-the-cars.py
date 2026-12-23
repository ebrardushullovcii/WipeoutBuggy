# Six weapons at once on the buggy: the four new parts in their first places, with the mortar and the ducks. And the hot sauce on the motorcycle
# PLACE 2 262
A=weapon('tornado-drift');B_=weapon('bubble-blower');C=weapon('meteor-landing');E_=weapon('fire-trail');p,d,n=road(2,262)
c,o=bring(ART+'/weapons-and-items/weapons.blend');O={x.name:x for x in o};old=[]
for k,q in(('Mortar',(.93,1.02,1.31)),('DuckDispenser',(-.93,1.02,1.31))):old.append((still(list(O[k].children_recursive),'none',1,O[k]),T(q)))
drop(c);tu=[m for m in piece(B_['Tuba'],'Tuba_Blow',10) if 'RoofArms' not in m.name];h=yaw(-d)
buggy(p+n*1.25,h-34,0,0,[(piece(A['Washer'],'Washer_Idle',1),spot(SPOTS_['Washer'][0])),(tu,spot(SPOTS_['Tuba'][0])),(piece(C['Rex'],'Rex_Wave',4),spot(SPOTS_['Rex'][0])),(piece(E_['HotSauce'],'Sauce_Idle',1),spot(SPOTS_['HotSauce'][0]))]+old)
motorbike(p-n*2.3+d*.3,h+24,[(piece(E_['HotSauce'],'Sauce_Idle',1),T((-.467,1.284,.962),(18,0,4.1)))])
camera(on(p+d*6.8-n*.3,2.9),on(p,1.35)-n*.35,28);render()
