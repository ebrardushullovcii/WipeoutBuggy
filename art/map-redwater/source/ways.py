"""Does every way over Redwater work with a new, slow car? 60 km/h, 75 with boost, a weaker engine and slow sand.
python source/ways.py work/collision-new.npz"""
import sys,json;sys.path[:0]=['../map-coast/source'];import numpy as np,roam
from math import *
w=roam.load(sys.argv[1]);A=roam.args(w);p=json.load(open('work/map.json'));Q=np.zeros((0,4));NEW=(16.7,20.8);UP=(21.,26.4);WHY=['ran out of time','sea','STOPPED','reached the edge','arrived'];bad=0
def go(path,v,first=-1.,limit=90,trace=False,power=9.):
 q=np.array(path,float)[:,:2];a=atan2(q[1,1]-q[0,1],q[1,0]-q[0,0]);t=np.full((int(limit*60),4),np.nan) if trace else Q
 r=roam.drive(*A,q[0,0],q[0,1],a,v,limit,t,q[1:].copy(),power,first,w['soft'],w['water']);return (r,t[~np.isnan(t[:,0])]) if trace else r
def free(x,y,deg,v,limit=6.,first=-1.,power=13.):
 t=np.full((int(limit*60),4),np.nan);r=roam.drive(*A,x,y,radians(deg),v,limit,t,np.zeros((0,2)),power,first,w['soft'],w['water']);return r,t[~np.isnan(t[:,0])]
def why(r):return WHY[r[0]]+(' by '+(w['names'][int(r[6])] if r[6]>=0 else 'steep ground') if r[0]==2 else '')+' after %.0f m, %.0f%% in the air'%(r[1],100*r[2]/max(.1,r[1]/16.7))
def thin(q,d=7.):
 o=[q[0]]
 for k in q:
  if hypot(k[0]-o[-1][0],k[1]-o[-1][1])>d:o.append(k)
 return [k[:2] for k in o]
def need(label,r,ok=(4,)):
 global bad;good=r[0] in ok;bad+=not good;print(('  ok ' if good else ' BAD '),label,why(r))
for n,q in zip(p['names'],p['roads']):
 q=[k for k in thin(q) if hypot(k[0],k[1])>17]
 for d,k in (('in',q),('out',q[::-1])):
  for v in NEW:need('%s %s %d km/h'%(n,d,v*3.6),go(k,v,0.))
r=thin(p['river']);need('Riverbed, one lap',go(r[:-2],NEW[0],0.));need('Riverbed, other way',go(r[::-1][:-2],NEW[0],0.));need('Mine',go(thin(p['mine']),NEW[0],0.));need('Mine back',go(thin(p['mine'])[::-1],NEW[0],0.))
need('Garage',go([(0,-52),(0,-20),(0,20),(0,50)],NEW[0],0.));need('Road to the gate',go([(63,-34),(89,-7),(120,12),(159,14),(212,14)],NEW[0],0.))
x,y,l,hw,lo,hi=p['mine_hall'];need('Over the mine roof',go([(x-68,y),(x,y),(x+20,y)],NEW[0]) if 0 else go([(x+4,y-34),(x+2,y-8),(x+24,y)],NEW[0],0.))
for i,(x,y,deg,wd,l,c,_) in enumerate(p['arches'],1):
 t=radians(deg);cx,cy=cos(t),sin(t);need('Arch %d through'%i,go([(x-34*cx,y-34*cy),(x,y),(x+34*cx,y+34*cy)],NEW[0]))
 need('Arch %d over'%i,go([(x+(wd/2+30)*cy,y-(wd/2+30)*cx),(x+(wd/2+6)*cy,y-(wd/2+6)*cx),(x,y),(x-(wd/2+6)*cy,y+(wd/2+6)*cx)],NEW[0]))
for i,(x,y,r,h,b) in enumerate(p['mesas'],1):
 n=sum(go([(x+(r+42)*cos(a),y+(r+42)*sin(a)),(x,y)],NEW[0],8.,30)[0]==4 for a in np.arange(12)*pi/6);print('     mesa %d: a new car gets up from %d of 12 sides'%(i,n));bad+=n<8
g=np.random.default_rng(3);G=w['G'];soft=w['soft'];n=k=0
while n<600:                                                       # from a standstill anywhere in the sand
 x,y=g.uniform(-320,320),g.uniform(-240,265);j,i=int((y-w['lo'][1])*2),int((x-w['lo'][0])*2)
 if soft[j,i]>.9 or not roam.clear(*A,np.array([[x,y,0.]]))[0]:continue                # not inside a rock or a duck
 n+=1;r,t=free(x,y,g.uniform(0,360),NEW[0],9.,0.,9.);k+=r[1]<45 and r[0]!=3
print('     starting from rest in the dunes, new car: %d of %d didn\'t get 45 m far'%(k,n));bad+=k>(18 if len(w['names'])>50 else 12)    # with everything in place, some start right in front of something
u=(52.1667,29.1887);x,y=p['cannon'];tx,ty=p['catch'];z0=float(roam.ground(G,w['lo'],x,y));hit=None
for s in np.arange(.2,5.95,.02):
 a=np.array([x+u[0]*s,y,z0+u[1]*s-4.905*s*s]);d=roam.ray(w['T'],w['start'],w['items'],w['m'],w['lo'],a,np.array([1.,0,0]),1.5)
 if d[1]>=0 or a[2]<roam.ground(G,w['lo'],a[0],a[1])+.5:hit=(round(s,2),a.round(1).tolist());break
print('     cannon flight:','clear, lands %.1f m above the pad after 6 s'%(z0+u[1]*6-4.905*36-roam.ground(G,w['lo'],tx,ty)) if hit is None or hit[0]>5.6 else 'HITS %s'%(hit,));bad+=hit is not None and hit[0]<5.6
print('Loot, by speeds that reach it');few=0
for name,x,y,z in p['loot']:
 ok=[]
 for v in (13.,)+NEW+UP:
  done=False
  for a in np.arange(0,360,15 if 'jump' not in name else 360):
   for back in (45,75) if 'jump' not in name else (76,):
    sx,sy=x-back*cos(radians(a)),y-back*sin(radians(a))
    if abs(sx)>340 or not -260<sy<284 or not roam.clear(*A,np.array([[sx,sy,0.]]))[0]:continue
    r,t=free(sx,sy,a,v,8.);d=np.hypot(t[:,0]-x,t[:,1]-y);m=(d<2.6)&(t[:,2]-z+.82>-2.6)&(t[:,2]-z+.82<1.7)
    if m.any():done=True;break
   if done:break
  if done:ok.append(round(v*3.6))
 few+=bool(ok) and ok[0]<=75;bad+=not ok;print('   ',name,ok or 'NOT REACHED')
print('A new car reaches %d of 12'%few);h=[(round(q[0]),round(q[1])) for q in p['resets'] if not roam.clear(*A,np.array([[q[0],q[1],0.]]))[0]];print('Reset points without room:',h or 'none');bad+=len(h);print('PROBLEMS',bad)
