# The four newest parts. Both cars from behind, where three of the four like to be
# PLACE 2 262
WS={k:weapon(k) for k in('ufo','black-hole-drain','seagull-swarm','crab-crew')};p,d,n=road(2,262);h=yaw(-d)
FL={'Arcade':('ufo','Arcade_Idle'),'Tub':('black-hole-drain','Tub_Scrub'),'FryBox':('seagull-swarm','FryBox_Guard'),'Toolbox':('crab-crew','Toolbox_Out')}
ARM={'Rear bumper':'HitchArms','Left running board':'HitchArms','Right running board':'HitchArms','Front bumper':'BumperArms'}
def on_car(n_,i,f):
 w,c=FL[n_];q=PARTS[n_]['spots'][i];return ([m for m in piece(WS[w][n_],c,f) if 'Arms' not in m.name or ARM.get(q[2],'-') in m.name],spot(q))
buggy(p+n*2.2,h-24,0,0,[on_car('Tub',0,20),on_car('FryBox',1,20),on_car('Toolbox',1,14),on_car('Arcade',2,30)])
buggy(p-n*2.2,h+180-28,0,0,[on_car('Tub',2,20),on_car('Arcade',1,30),on_car('FryBox',2,9),on_car('Toolbox',0,14)])
camera(on(p+d*7.8,2.9),on(p,1.25),28);render()
