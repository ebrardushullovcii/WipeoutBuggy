# The four newer parts: first places on one buggy, seen from behind; second and third places on the other, seen from the front
# PLACE 2 262
WS={k:weapon(k) for k in('tornado-drift','bubble-blower','meteor-landing','fire-trail','loud-speakers','disco-ball','harpoon-chain','giant-octopus')};p,d,n=road(2,262);h=yaw(-d)
FL={'Speakers':('loud-speakers','Speakers_Beat'),'Podium':('disco-ball','Dillo_Groove'),'Kennel':('harpoon-chain','Kennel_Wait'),'Octopus':('giant-octopus','Octopus_Read'),'HotSauce':('fire-trail','Sauce_Idle'),'Tuba':('bubble-blower','Tuba_Idle'),'Rex':('meteor-landing','Rex_Wave'),'Washer':('tornado-drift','Washer_Idle')}
def on_car(n_,i,f,arms=''):
 w,c=FL[n_];return ([m for m in piece(WS[w][n_],c,f) if 'Arms' not in m.name or (arms and arms in m.name)],spot(PARTS[n_]['spots'][i]))
buggy(p+n*2.15,h-22,0,0,[on_car('Speakers',0,7,'RoofArms'),on_car('Podium',0,13,'RoofArms'),on_car('Octopus',0,10),on_car('Kennel',0,7),on_car('HotSauce',0,1),on_car('Tuba',0,1)])
buggy(p-n*2.15,h+180-30,0,0,[on_car('Kennel',2,7,'BumperArms'),on_car('Speakers',1,6),on_car('Octopus',0,10),on_car('Podium',0,30,'RoofArms'),on_car('Washer',1,1),on_car('Rex',0,4)])
camera(on(p+d*7.6,3.2),on(p,1.55),28);render()
