# The other corners of Redwater. Runs inside build.py. Each has one thing to steer by; what's beside it is never solid.
def low(x,y,l,w,t):
 """Height of the lowest ground under a long thing."""
 c,k=cos(radians(t)),sin(radians(t));return min(ht(x+a*c-b*k,y+a*k+b*c) for a in np.linspace(-l/2,l/2,9) for b in (-w/2,0,w/2))
put('Whale skeleton',300,-44,low(300,-44,34,10,60)+.25,60,1.,'06',0)                   # east, on the way from Kiln Bend. You drive through its ribs
put('Rubber duck',48,272,ht(48,272)-.3,205,1.05,'06',1,.5)                             # north, behind North Rim
put('Sandcastle',-299,136,low(-299,136,10,8,20)-.1,20,1.05,'06',1)                     # west, north of the Old Mine
for i in range(5):                                                                    # beach huts you can knock over
 put('Drum beach hut %d'%(i%3),207+i*3.3,-186.5+.25*(i%2),None,r.uniform(-7,7),1.,'07',0,.5,sink=.03);put('Drum beach hut %d'%((i+1)%3),-232.5+.9*i,-178+i*3.2,None,-98+r.uniform(-7,7),1.,'07',0,.5,sink=.03)
put('Deck chairs',216,-193.5,None,8,1.1,'06',0,.7);put('Deck chairs',-240,-170,None,-95,1.1,'06',0,.7);put('Sign • tide',-226,-161,None,-80,1.05)
for k,(x,y,t) in enumerate([(283,-33,40),(312,-24,120),(-310,150,75),(66,262,20),(-322,-20,10)]):put('Rowing boat %d'%(k%3),x,y,None,t,1.1,'06',0,.8,(9,-12,8,-7,11)[k],0,.1)
for k,(x,y,q) in enumerate([(-82,-27,1.05),(137,84,.95),(-34,222,1.),(-277,-13,1.),(240,-98,1.),(196,150,1.)]):
 if free(x,y,8):put('Red rock • balanced %d'%(k%3),x,y,None,k*70,q,'03',1,.15,sink=.25);GROUPS.append((x,y,6,['Joshua_0%d'%(k%2)] if k%2 else [],[('Barrel',2),('Paddle',1)],[('Marigold',7),('Goldgrass',5)],k*40));busy.append((x,y,4.2*q));group(*GROUPS[-1])
