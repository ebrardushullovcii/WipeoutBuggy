# Do any six weapons still fit on the car? Runs the place solver of more-weapons with the newest super weapons added. Writes only into work/sweeps
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));MW_=os.path.join(D_,'..','..','more-weapons','source');__file__=os.path.join(MW_,'places.py');t=open(__file__,encoding='utf8').read();sys.path.insert(0,MW_);sys.argv=['x','--']
i=t.index("exec(open(os.path.dirname");k=t.index("from mathutils.bvhtree");t=t[:i]+"exec(open(MW_+'/kit.py').read());ROOT=os.path.dirname(D_)\n"+t[k:]
NEW={'KrakenKennel':(dict(weapon='Kraken',root='KrakenKennel',step=3,spots=[((0,1.60,1.505),180,'Rear wing, middle'),((0,2.36,.47),180,'Rear bumper'),((0,-1.07,1.045),180,'Hood, middle'),((0,-2.10,.60),0,'Front bumper'),((-1.04,1.06,1.31),180,'Right rear fender'),((1.04,1.06,1.31),180,'Left rear fender')],replaces=('Octopus','Kennel')),'super-weapons/kraken.blend'),
 'DJBooth':(dict(weapon='Dance floor',root='DJBooth',step=3,spots=[((-.80,.13,2.0),180,'Right edge of the roof'),((0,-1.02,1.045),180,'Hood, middle'),((.80,.13,2.0),0,'Left edge of the roof')],replaces=('Podium','Speakers')),'super-weapons/dance-floor.blend')}
NEW['NightShift']=(dict(weapon='Ghost army',root='NightShift',step=3,spots=[((0,.30,2.18),180,'Roof, middle'),((0,-1.10,1.045),180,'Hood, middle'),((0,1.76,1.505),180,'Rear wing, middle'),((0,2.46,.5),180,'Rear bumper'),((0,-2.40,.6),180,'Front bumper'),((-1.62,0,.42),-90,'Right running board'),((1.62,0,.42),90,'Left running board'),((1.16,1.46,1.34),180,'Left rear fender'),((-1.16,1.46,1.34),180,'Right rear fender')],replaces=('IroningBoard','BabySeat')),'super-weapons/ghost-army.blend')
NEW['LaserCat']=(dict(weapon='Storm grid',root='LaserCat',step=3,spots=[((0,.30,2.18),0,'Roof, middle'),((0,-1.15,1.045),0,'Hood, middle'),((0,1.98,1.53),0,'Rear wing, edge'),((0,2.50,.5),0,'Rear bumper'),((0,-2.45,.6),0,'Front bumper'),((-1.62,0,.42),0,'Right running board'),((1.62,0,.42),0,'Left running board'),((1.16,1.46,1.34),0,'Left rear fender'),((-1.16,1.46,1.34),0,'Right rear fender')],replaces=('Cat','Ant_L')),'super-weapons/storm-grid.blend')
MORE_PLACES=[((.56,1.835,.78),0,'Left exhaust'),((0,-1.02,1.25),0,'Hood, middle')]     # for the dancing hot sauce
a="exec(open(SRC+'/place_list.py').read())";assert a in t
t=t.replace(a,a+"\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES[f_]=[n_]\nfor q_ in MORE_PLACES:\n if q_ not in PARTS['SauceDancer']['spots']:PARTS['SauceDancer']['spots'].append(q_)\n").replace("print('RESULT","print('OUT")
exec(t[:t.index("json.dump({'note'")])
from collections import Counter as C_
c_=C_(n for s in FAIL for n in s);print('OUT failing sets per part',c_.most_common())
for n in NEW:print('OUT',n,'in',c_[n],'failing sets',[s for s in FAIL if n in s])
