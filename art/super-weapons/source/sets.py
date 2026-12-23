# Do any six weapons still fit on the car? Runs the place solver of more-weapons with the newest super weapons added. Writes only into work/sweeps
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));MW_=os.path.join(D_,'..','..','more-weapons','source');__file__=os.path.join(MW_,'places.py');t=open(__file__,encoding='utf8').read();sys.path.insert(0,MW_);sys.argv=['x','--']
i=t.index("exec(open(os.path.dirname");k=t.index("from mathutils.bvhtree");t=t[:i]+"exec(open(MW_+'/kit.py').read());ROOT=os.path.dirname(D_)\n"+t[k:]
NEW={'KrakenKennel':(dict(weapon='Kraken',root='KrakenKennel',step=3,spots=[((0,1.60,1.505),180,'Rear wing, middle'),((0,2.36,.47),180,'Rear bumper'),((0,-1.02,1.045),180,'Hood, middle'),((0,-2.10,.60),0,'Front bumper')],replaces=('Octopus','Kennel')),'super-weapons/kraken.blend'),
 'DJBooth':(dict(weapon='Dance floor',root='DJBooth',step=3,spots=[((-.80,.13,2.0),180,'Right edge of the roof'),((0,-1.02,1.045),180,'Hood, middle')],replaces=('Podium','Speakers')),'super-weapons/dance-floor.blend')}
a="exec(open(SRC+'/place_list.py').read())";assert a in t
t=t.replace(a,a+"\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES[f_]=[n_]\n").replace("print('RESULT","print('OUT")
exec(t[:t.index("json.dump({'note'")])
