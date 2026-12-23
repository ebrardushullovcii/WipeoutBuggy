"""Does every way over the dam work with a new, slow car? 60 km/h, 75 with boost, and a weaker engine.
python source/ways.py roads|places|loot|safe [collision.npz]   Four independent parts; run them side by side."""
import sys,json;sys.path[:0]=['../map-coast/source'];import numpy as np,roam
from math import *
part=sys.argv[1];w=roam.load(sys.argv[2] if len(sys.argv)>2 else 'work/collision.npz');w['water']=-50.;A=roam.args(w);p=json.load(open('work/map.json'));Q=np.zeros((0,4));NEW=(16.7,20.8);UP=(21.,26.4);G=w['G'];lo=w['lo'];bad=0
WHY=['ran out of time','sea','STOPPED','reached the edge','arrived'];ht=lambda x,y:float(roam.ground(G,lo,x,y))
def go(path,v,first=-1.,limit=90,power=9.,above=-99.,trace=False):
 q=np.array(path,float)[:,:2];a=atan2(q[1,1]-q[0,1],q[1,0]-q[0,0]);t=np.full((int(limit*60),4),np.nan) if trace else Q;r=roam.drive(*A,q[0,0],q[0,1],a,v,limit,t,q[1:].copy(),power,first,w['soft'],w['water'],.45,above);return (r,t[~np.isnan(t[:,0])]) if trace else r
def free(x,y,deg,v,limit=6.,first=-1.,power=13.,above=-99.):
 t=np.full((int(limit*60),4),np.nan);r=roam.drive(*A,x,y,radians(deg),v,limit,t,np.zeros((0,2)),power,first,w['soft'],w['water'],.45,above);return r,t[~np.isnan(t[:,0])]
def why(r):return WHY[r[0]]+(' by '+(w['names'][int(r[6])] if r[6]>=0 else 'steep ground')+' at %.0f, %.0f'%(r[4],r[5]) if r[0]==2 else '')+' after %.0f m'%r[1]
def thin(q,d=7.):
 o=[q[0]]
 for k in q:
  if hypot(k[0]-o[-1][0],k[1]-o[-1][1])>d:o.append(k)
 return [k[:2] for k in o]
def need(label,r,ok=(4,)):
 global bad;good=r[0] in ok;bad+=not good;print(('  ok ' if good else ' BAD '),label,why(r))
def polar(deg,s):t=radians(deg);return (460+s)*sin(t),260-(460+s)*cos(t)
def fair(x,y):return abs(x)<380 and -324<y<332 and bool(roam.clear(*A,np.array([[x,y,0.]]))[0])
if part=='roads':
 for n,q in zip(p['names'],p['roads']):
  q=[k for k in thin(q) if hypot(k[0],k[1])>17]
  for d,k in (('in',q),('out',q[::-1])):
   for v in NEW:need('%s %s %d km/h'%(n,d,round(v*3.6)),go(k,v,0.))
 r=thin(p['arrival'])[6:];need('In from the race',go(r,NEW[0],0.));need('Back to the gate',go(r[::-1],NEW[0],0.));need('Garage',go([(0,-52),(0,-20),(0,20),(0,50)],NEW[0],0.))
 c=thin(p['crest'],9.);need('Along the crest',go(c,NEW[0],0.));need('Along the crest, other way',go(c[::-1],NEW[0],0.));need('Along the crest, 95 km/h',go(c,UP[1],-1.,power=13.))
 for x,y,g in p['gates']:
  need('Gate %+d under the bridge, out'%g,go([polar(g,s) for s in (-75,-30,0,30,75)],NEW[0]));need('Gate %+d under the bridge, back'%g,go([polar(g,s) for s in (75,30,0,-30,-75)],NEW[0]))
 # The king's road is wide enough for the king: 17 m with nothing solid in the way
 T=np.load('work/collision.npz')['tri'];tight=[]
 for n,q in zip(p['names'],p['roads']):
  c=T[:,:,:2].mean(1);d=min(float(np.hypot(*(c-np.array(k)[:2]).T).min()) for k in q[::6] if hypot(k[0],k[1])>34);tight.append((n,round(d,1)));bad+=d<8.5
 q=np.array(p['roads'][3]);side=[]
 for a,b in zip(q[:-8:4],q[8::4]):
  if hypot(a[0],a[1])<34:continue
  u=(b-a)[:2]/np.hypot(*(b-a)[:2]);h=[ht(a[0]-u[1]*k,a[1]+u[0]*k) for k in np.linspace(-9.5,9.5,9)];side.append(max(h)-min(h))
 print('     King\'s Road over his full 19 m: height differs by %.1f m in the middle, %.1f m at worst'%(np.median(side),max(side)));bad+=max(side)>2.5
 off=[]
 for a in q[::20]:
  if hypot(a[0],a[1])<46:continue
  P=np.array([[u,v,ht(a[0]+u,a[1]+v)] for u in range(-15,16,3) for v in range(-15,16,3) if hypot(u,v)<=15]);M=np.c_[P[:,:2],np.ones(len(P))];off.append(abs(P[:,2]-M@np.linalg.lstsq(M,P[:,2],rcond=None)[0]).max())
 k=np.array(p['king'])[:160];d=np.diff(k,axis=0);fall=degrees(np.max(np.arctan2(-d[:,2],np.hypot(d[:,0],d[:,1]))))
 print('     where he is beaten, 15 m around him: at most %.1f m off level, middle %.1f; his way down is %.0f degrees at its steepest'%(max(off),np.median(off),fall));bad+=max(off)>1.6 or fall>31
 x,y,r,f=p['kingpool'];h=[ht(x+k*r*.8*cos(a),y+k*r*.8*sin(a)) for a in np.arange(12)*pi/6 for k in (.4,1)];print('     his pool: %.1f to %.1f m deep in wave 14'%(5-max(h),5-min(h)));bad+=max(h)>4
 print('     nearest solid thing to the middle of each road, m:',tight)
if part=='places':
 for i,(x,y,r,h,b) in enumerate(p['mesas'],1):
  k=[a for a in range(0,360,30) if fair(x+(r+46)*cos(radians(a)),y+(r+46)*sin(radians(a)))];n=sum(go([(x+(r+46)*cos(radians(a)),y+(r+46)*sin(radians(a))),(x,y)],NEW[0],8.,30)[0]==4 for a in k);print('     hill %d: a new car gets up from %d of %d sides'%(i,n,len(k)));bad+=n<.7*len(k)
 for name,s0,s1 in (('up the front',-75,-2),('up the back',75,2)):
  a=np.arange(-54,55,3);k=[g for g in a if fair(*polar(g,s0))];f=[int(g) for g in k if go([polar(g,s0),polar(g,s1)],NEW[0],8.,30)[0]!=4];print('     the dam %s: %d of %d places'%(name,len(k)-len(f),len(k)),'not at degrees %s'%f if f else '');bad+=len(f)>1
 R=(24.7,22.9,21.1);rows=lambda x:[y+(6 if x>-16 else 0) for y in (98,122,146)]
 for x in (-64,-52,-8,2):                                      # from the tank side over all three roofs, and back
  for v in NEW+UP:
   r,t=free(x,72,90,v,6.);z=[(t[abs(t[:,1]-y)<5.5][:,2].max() if (abs(t[:,1]-y)<5.5).any() else 0)-h for y,h in zip(rows(x),R)];good=min(z)>-.4
   bad+=not good;print(('  ok ' if good else ' BAD '),'roof to roof at x %d, %d km/h'%(x,round(v*3.6)))
 for x,v in ((-64,NEW[1]),(-64,UP[1]),(0,NEW[1]),(0,UP[1])):r,t=free(x,190,-90,v,8.);top=[t[abs(t[:,1]-y)<5.5][:,2].max() if (abs(t[:,1]-y)<5.5).any() else 0 for y in rows(x)];good=top[2]>R[2]-.4 and top[1]>R[1]-.4 and top[0]>R[0]-.4;print('  ok ' if good else '     only part of the way','back over the roofs from the north at x %d, %d km/h'%(x,round(v*3.6)),np.round(top,1).tolist())
 for y in (110,134):
  for d in (1,-1):need('town street y %d, %s'%(y,'east' if d>0 else 'west'),go([(-100,y),(-46,y),(-30,y-2 if y<120 else y+4),(-14,y+6),(34,y+6)][::d],NEW[0]))
 for d in (1,-1):need('gap between the houses, %s'%('down to the square' if d>0 else 'back up'),go([(-16,82),(-16,97),(-16,112),(-26,116)][::d],NEW[0],0.))
 n=0
 for x,y,R in p['rounds']:
  k=0;m=0
  for a in range(0,360,20):
   sx,sy=x-(R+22)*cos(radians(a)),y-(R+22)*sin(radians(a))
   if fair(sx,sy):m+=1;k+=free(sx,sy,a,NEW[1],3.)[0][9]>0
  n+=k<.6*m
  if k<.8*m:print('       hump at %d, %d throws you from %d of %d sides'%(x,y,k,m))
 print('     round humps that throw you from most sides: %d of %d'%(len(p['rounds'])-n,len(p['rounds'])));n=min(hypot(q[1]-x,q[2]-y)-R-4 for q in p['sites'] for x,y,R in p['rounds']);print('     from a hump\'s edge to the nearest tower: %.1f m at least'%n);bad+=n<4.5
 q=[(-65,150),(-63,160),(-56,185),(-48,212),(-40,236)];need('over the sandbar to the Lonely island',go(q,NEW[0],0.));print('     the sandbar is at least %.1f m above the full lake'%(min(ht(-65+18*t,152+64*t) for t in np.linspace(.05,1,30))-20))
 for n,x,y,z,t in p['landmarks'][:2]:                                  # over the boat house and the fish ladder, from the ramp at the back
  c,s_=cos(radians(t)),sin(radians(t));k=0;r0=0
  for v in NEW+UP:
   for u in (-2,0,2):r,q=free(x+u*c-34*s_,y+u*s_+34*c,t-90,v,6.);f=[a for a in q if abs((a[0]-x)*c+(a[1]-y)*s_)<4 and -9<-(a[0]-x)*s_+(a[1]-y)*c<-3];k+=bool(f) and max(a[2] for a in f)>z+2.9;r0+=r[0]==2 and r[1]<55
  print('     %s: %d of 12 runs go over it, %d end in a stop right after'%(n,k,r0));bad+=k<9 or r0>3
 need('across the square',go([(-38,108),(-37,125),(-36,137)],NEW[0],0.));need('over the fountain',go([(-28,106),(-28,125),(-28,139)],NEW[0],0.))
 for v in NEW+UP:                                                      # the two new jumps
  r,t=free(-32,74,90,v,7.);k=t[t[:,1]>104.5];far=k[k[:,2]>20.7];print('     hump over the square, %d km/h: %s'%(round(v*3.6),'flies over the whole square' if len(k) and (k[(k[:,1]>118)&(k[:,1]<132)][:,2]>17.5).all() else 'lands in the square'),'and stops' if r[0]==2 and r[1]<90 else 'and drives on');bad+=r[0]==2 and r[1]<60
  r,t=free(-74,122,0,v,7.,above=22.);k=t[(t[:,0]>-16)&(t[:,0]<8)];print('     boat ramp, %d km/h: %s'%(round(v*3.6),'over the square onto the roof' if len(k) and k[:,2].max()>22.3 else 'lands in the square'),'and stops' if r[0]==2 and r[1]<80 else 'and drives on')
 for k,n in (('cones','kicker'),('barges','ferry')):
  m=fly=stop=0
  for x,y,*_ in p[k]:
   for a in range(0,360,20):
    sx,sy=x-46*cos(radians(a)),y-46*sin(radians(a))
    if not fair(sx,sy):continue
    m+=1;r,t=free(sx,sy,a,NEW[1],5.);fly+=r[9]>0;stop+=r[0]==2
  print('     every %s, any side: %d of %d runs fly, %d stopped'%(n,fly,m,stop));bad+=fly<.8*m
 x,y,r,h,f=p['plug'];n=sum((lambda t:(np.hypot(t[:,0]-x,t[:,1]-y)<4).any())(free(x+62*cos(a),y+62*sin(a),degrees(a)+180,NEW[0],9.)[1]) for a in np.arange(12)*pi/6);print('     the Plughole swallows a new car from %d of 12 sides'%n);bad+=n<8
 tx,ty=p['catch'];T=p['flight_seconds'];u=((tx-x)/T,(ty-y)/T,(ht(tx,ty)-f)/T+9.81*T/2);hit=None
 for s in np.arange(.4,T-.05,.02):
  a=np.array([x+u[0]*s,y+u[1]*s,f+u[2]*s-4.905*s*s]);d=roam.ray(w['T'],w['start'],w['items'],w['m'],lo,a,np.array([1.,0,0]),1.5)
  if d[1]>=0 or a[2]<ht(a[0],a[1])+.5:hit=(round(s,2),a.round(1).tolist());break
 print('     Plughole flight:','clear, %.0f m far and %.0f m high'%(hypot(tx-x,ty-y),u[2]**2/19.62) if hit is None or hit[0]>T-.5 else 'HITS %s'%(hit,));bad+=hit is not None and hit[0]<T-.5
if part=='loot':
 few=0;spots=p['loot']+[['Hoop %d'%i,*q[:3]] for i,q in enumerate(p['hoops'],1)]+[['Golden Duck',*p['duck'],ht(*p['duck'])+.8],['Duck pond',*p['pond'],ht(*p['pond'])+.8],['Wheel of Misfortune',*p['wheel'],ht(*p['wheel'])+.8],['Sandcastle',*p['castle'][:2],ht(*p['castle'][:2])+.8],['Cart wheel',*p['cartwheel'],ht(*p['cartwheel'])+.8]]
 for name,x,y,z in spots:
  ok=[]
  for v in (13.,)+NEW+UP:
   done=False
   for a in ([degrees(atan2(260-y,-x))+180+k for k in (0,-3,3)] if name in('Long jump',) or name.startswith('Hoop') else np.arange(0,360,15)):
    for back in ((95,115) if name in('Long jump',) or name.startswith('Hoop') else (30,45,75)):
     sx,sy=x-back*cos(radians(a)),y-back*sin(radians(a))
     if abs(sx)>380 or not -324<sy<332:continue
     roof=24. if 'roof' in name else 44. if 'Over' in name else -99.
     if not fair(sx,sy) and roof<0:continue
     r,t=free(sx,sy,a,v,9.,above=roof);d=np.hypot(t[:,0]-x,t[:,1]-y);R=4. if name.startswith('Hoop') else 2.6;m=(d<R)&(abs(t[:,2]+.82-z)<(4. if name.startswith('Hoop') else 2.2))
     if m.any():done=True;break
    if done:break
   if done:ok.append(round(v*3.6))
  few+=bool(ok) and ok[0]<=75;bad+=not ok;print('   ',name,ok or 'NOT REACHED')
 print('A new car reaches %d of %d'%(few,len(spots)))
 x,y,g=p['leap']
 for v in (14.,16.7,18.3,20.8):
  r,t=free(*polar(g,-60),g-90,v,9.);n=sum(((np.hypot(t[:,0]-q[0],t[:,1]-q[1])<4)&(abs(t[:,2]+.82-q[2])<3.7)).any() for q in p['hoops']);print('     Leap of Shame at %d km/h: %d of 5 hoops'%(round(v*3.6),n))
if part=='safe':
 g=np.random.default_rng(3)
 for name,test in (('lake floor',lambda x,y,z:z<14 and hypot(x,y-260)<360),('behind the dam',lambda x,y,z:hypot(x,y-260)>505)):
  n=k=0;where=[]
  while n<900:
   x,y=g.uniform(-370,370),g.uniform(-315,320);z=ht(x,y)
   if not test(x,y,z) or not fair(x,y):continue
   n+=1;r,t=free(x,y,g.uniform(0,360),NEW[0],9.,0.,9.)
   if r[1]<45 and r[0]!=3:k+=1;where.append((round(x),round(y)))
  print('     starting from rest, %s: %d of %d didn\'t get 45 m far'%(name,k,n),where[:6]);bad+=k>18
 n=k=0;where=[]
 while n<400:                                                        # from anywhere behind the dam back to the tank's side, straight over or through
  x,y=g.uniform(-370,370),g.uniform(-315,-60)
  if hypot(x,y-260)<505 or not fair(x,y):continue
  n+=1;a=atan2(260-y,-x);r=go([(x,y),(x+(hypot(x,y-260)-385)*cos(a),y+(hypot(x,y-260)-385)*sin(a))],NEW[0],0.,60)
  if r[0]!=4:k+=1;where.append(why(r))
 print('     back over the dam from behind, straight on: %d of %d fail'%(k,n),sorted(where)[:24]);bad+=k>12
 h=[(i,round(q[0]),round(q[1])) for i,q in enumerate(p['resets'],1) if not fair(q[0],q[1])];print('Reset points without room:',h or 'none');bad+=len(h)
 for L,wv in zip(p['levels'],p['from_wave']):print('     wave %d: %d of %d reset points are dry'%(wv,sum(ht(q[0],q[1])>L for q in p['resets']),len(p['resets'])))
 dry=[[n,min(k[2] for k in q)-L] for n,q,L in zip(p['names'],p['roads'],p['levels'])];print('     lowest point of each road above its lake:',[(n,round(d,1)) for n,d in dry]);bad+=sum(d<.3 for _,d in dry)
if part=='safe':                                                       # tower squares near every road, as the waves need them: within 20 m, within 30 m, and in the last third before the tank
 want=[(6,8,3),(6,8,3),(6,8,3),(5,7,2)];print('Tower squares that are dry when their road opens: within 20 m, within 30 m, of those in the last third')
 for r,(n,q,L) in enumerate(zip(p['names'],p['roads'],p['levels'])):
  q=np.array(q)[:,:2];near=[(float(np.hypot(*(q-[x,y]).T).min()),float(np.hypot(*(q[len(q)*2//3:]-[x,y]).T).min())) for _,x,y,_,_ in p['sites'] if ht(x,y)>L];got=(sum(a<=20 for a,b in near),sum(a<=30 for a,b in near),sum(b<=30 for a,b in near));good=all(a>=b for a,b in zip(got,want[r]));bad+=not good;print('  ok ' if good else ' BAD ',n,got,'wanted',want[r])
 print('     dry in wave 1: %d of %d'%(sum(ht(q[1],q[2])>p['levels'][0] for q in p['sites']),len(p['sites'])))
 q=p['sites'][35:];n=min(hypot(a[1]-b[1],a[2]-b[2]) for a in q for b in p['sites'] if a is not b);print('     the eight ring squares: %.1f m to the next tower, %.0f to %.0f m from the tank, all dry in wave 1: %s'%(n,min(hypot(a[1],a[2]) for a in q),max(hypot(a[1],a[2]) for a in q),all(ht(a[1],a[2])>20.9 for a in q)));bad+=n<18.5
print(part,'PROBLEMS',bad)
