# Tries shifted positions for a part and prints what blocks each of them and whether the car is touched. Uses the shapes places.py has saved.
# probe.py 'Speakers:0.8,0,2,0;0.9,-0.1,2,0' 'Rex:0.15,1.72,1.505,180'
import os,sys;_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'places.py')).read();_i=_s.index('K=list(NODE)')
__file__=os.path.abspath(__file__).replace('probe.py','places.py');exec(compile(_s[:_i],__file__,'exec'))
for a in ARGS:
 n,l=a.split(':')
 for c in l.split(';'):
  x,y,z,t=map(float,c.split(','))
  v,f=SHAPE[n];q=place(v,f,((x,y,z),t));b=['%s %d'%(m,j+1) for (m,j),o in NODE.items() if m!=n and hit(q,o)];print('RESULT %-9s %-24s'%(n,c),'car',{k:hit(q,o) for k,o in CAR.items() if hit(q,o)},'| blocked by',sorted(b))
