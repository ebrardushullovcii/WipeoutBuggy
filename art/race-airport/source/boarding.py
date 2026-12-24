"""Chase the rolling plane. The coast's test car (map-coast/source/roam.py) with a second set of shapes that moves: Flight 10's ramp and hold.
Tests single cars at every speed and delay, on every line, then whole packs. The plane is the boxes of the game's own code. Run source/verify.py first.
python source/boarding.py   (under a minute; writes boarding-results.json)"""
import sys,json,csv;sys.path[:0]=['source'];import numpy as np,numba;sys.path.append('../map-coast/source');import roam   # numba first: map-coast has a coverage.py too
from roam import floor_at,ray,ground
from numba import njit
from math import *
import route as R
from multiprocessing import Pool
q=dict(np.load('work/collision-game.npz'));names=list(q['names']);j=names.index('Flight_10_floor');on=q['id']==j;PARK=R.L+4.
np.savez('work/collision-noplane.npz',**{**q,'tri':q['tri'][~on],'id':q['id'][~on]})
t=q['tri'][on];lo,hi=t.min((0,1)),t.max((0,1));gx=np.arange(floor(lo[0])-8.,hi[0]+9);gy=np.arange(floor(lo[1])-8.,hi[1]+9);np.savez('work/collision-plane.npz',tri=t,id=0*q['id'][on],names=np.array(['Flight 10']),gx=gx.astype('f4'),gy=gy.astype('f4'),H=np.full((len(gy),len(gx)),-90.),water=-99.)
W=roam.args(roam.load('work/collision-noplane.npz'));M=roam.args(roam.load('work/collision-plane.npz'));X0,Y0,HEAD=(float(k) for k in R.line(R.CALL));C0,S0=cos(HEAD),sin(HEAD);DT=1/60.
TT=np.arange(0,130,DT);TAIL,TV=R.plane(TT);TABLE=np.stack([TAIL-R.CALL,TV],1)
HOLD=46.
@njit(cache=True)
def top(W,M,x,y,z,ox,oy,shut):
 a=floor_at(W[0],W[1],W[3],W[4],W[5],W[6],W[7],x,y,z)[0]
 if shut:return a,False
 X=x-ox;Y=y-oy;lo=M[6]
 if X<lo[0]+1 or Y<lo[1]+1 or X>lo[0]+M[7].shape[1]*.5-1 or Y>lo[1]+M[7].shape[0]*.5-1:return a,False
 b=floor_at(M[0],M[1],M[3],M[4],M[5],M[6],M[7],X,Y,z)[0]
 return (b,True) if b>a else (a,False)
@njit(cache=True)
def chase(W,M,TABLE,X0,Y0,C0,S0,park,last,length,back,u0,turn,speed,delay,aim,limit,sx,sy):
 """A car starts `back` metres before the call, `delay` seconds after the first racer passed it. aim: how much of its line it keeps when it sees the door.
 sx, sy: its seat. From the line on it drives like ARacePlane::Settle in the game, which gives up after eight seconds and flies it to the seat.
 Returns result (1 in its seat, 2 over the line, but it has to be flown there, 3 late, 4 stuck, 0 time), seconds from the call to the line, side at the line, bumps, highest bounce, seconds until it is still inside or over the last line, station."""
 dt=1/60.;x=X0-C0*back+S0*u0;y=Y0-S0*back-C0*u0;a=np.arctan2(S0,C0)+turn;c=np.cos(a);s=np.sin(a);v=speed;t=delay;vz=0.;air=False
 z=ground(W[7],W[6],x,y);z=top(W,M,x,y,z+.8,0.,0.,True)[0];line=-1.;side=0.;bumps=0;slow=0.;hop=0.;d=np.zeros(3);o=np.zeros(3);n=np.zeros(2)
 for step in range(int(limit*60)):
  i=min(max(int(t*60),0),len(TABLE)-1);tail=TABLE[i,0] if t>0 else TABLE[0,0];vp=TABLE[i,1] if t>0 else 0.;shut=tail>=last and line<0            # whoever is over the line stays on board when the door closes
  ox=C0*(tail-park);oy=S0*(tail-park);st=(x-X0)*C0+(y-Y0)*S0;u=(x-X0)*S0-(y-Y0)*C0
  if line<0 and st>=tail and not shut:line=t;side=u
  if line<0 and shut and st>=length:return 3,t,u,bumps,hop,t,st
  # ---- steer for a point ahead on the own line, and for the door once it is near
  far=tail-st;want=u0
  if not shut and far<70:want=u0*aim
  look=6+v*.35
  if line>=0:want=sy;look=min(max(tail+sx-st,4.),10.)
  off=np.arctan2(-(want-u)*C0+look*S0,(want-u)*S0+look*C0);e=off-np.arctan2(s,c);e=np.arctan2(np.sin(e),np.cos(e))
  if not air:most=min(2.2,24./max(v,4.))*dt;e=min(max(e,-most),most);cc=c*np.cos(e)-s*np.sin(e);s=c*np.sin(e)+s*np.cos(e);c=cc
  f=0.;r=0.;ride=False
  for w in (-.95,.95):
   f+=.5*top(W,M,x+c*1.05-s*w,y+s*1.05+c*w,z,ox,oy,shut)[0];r+=.5*top(W,M,x-c*1.05-s*w,y-s*1.05+c*w,z,ox,oy,shut)[0]
  mid,ride=top(W,M,x,y,z,ox,oy,shut);base=max(.5*(f+r),mid-.35);slope=(max(f,z-.6)-max(r,z-.6))/2.1;vf=vp*(c*C0+s*S0) if ride or f>base+.05 else 0.;w=v-vf      # on the plane, only the speed against it counts
  if air:
   vz-=9.81*dt;z+=vz*dt
   if z<=base:z=base;vz=w*slope;air=False
   else:hop=max(hop,z-base)
  else:
   fall=z+vz*dt-4.905*dt*dt
   if base<fall:
    z=fall;vz-=9.81*dt
    if z>base+.2:air=True
   else:
    up=vz;z=base;vz+=(w*slope-vz)*.45;loss=.45*max(0.,vz-up-.5);w=max(abs(w)-loss,0.)*(1 if w>=0 else -1);
    if vz>up and w>0:w=sqrt(max(w*w-(vz*abs(vz)-up*abs(up)),0.))
    v=w+vf
   if not air:
    goal=speed
    if line>=0:goal=vp+sqrt(max(0.,11*(tail+sx-st)));goal=max(min(goal,v),min(goal,vp+8))      # inside: brake against the plane, or creep on
    pull=13.*min(max((1-v/max(goal,.1))*2.4,0.),1.)-9.81*slope/sqrt(1+slope*slope)*.4
    if v>goal:pull-=min((v-goal)*3.,9.) if line>=0 else min((v-goal)*.9,7.)
    v=max(v+pull*dt,0.)
  # ---- walls, of the world and of the plane
  l=sqrt(1+slope*slope);d[0]=c/l;d[1]=s/l;d[2]=slope/l
  for which in (0,1):
   if which==1 and shut:continue
   Q=W if which==0 else M;dx=0. if which==0 else ox;dy=0. if which==0 else oy;vw=vf if which==1 else 0.;reach=1.62+max(v-(vp*(c*C0+s*S0) if which else 0.),0)*dt;near=reach;hit=False
   for h in (.62,1.,1.7):
    for w1 in (-.95,0.,.95):
     o[0]=x-s*w1-dx;o[1]=y+c*w1-dy;o[2]=z+h;tt,k=ray(Q[0],Q[3],Q[4],Q[5],Q[6],o,d,reach)
     if k>=0 and tt<near and abs(Q[1][k,2])<.64:near=tt;n[0]=Q[1][k,0];n[1]=Q[1][k,1];hit=True
   if hit:
    m=hypot(n[0],n[1])+1e-9;nx=n[0]/m;ny=n[1]/m;into=c*nx+s*ny
    if into>0:nx=-nx;ny=-ny;into=-into
    tx=c-into*nx;ty=s-into*ny;keep=hypot(tx,ty);bumps+=1
    if keep<.5:v=vp if which else 0.;x+=nx*.1;y+=ny*.1
    else:v=vw+(v-vw)*keep;tx+=nx*.12;ty+=ny*.12;m=hypot(tx,ty);c=tx/m;s=ty/m;x+=nx*.08;y+=ny*.08
  x+=c*v*dt;y+=s*v*dt;t+=dt
  if line>=0 and ride and hypot(tail+sx-st,u-sy)<1.5 and abs(v-vp)<.9:return 1,line,side,bumps,hop,t,st
  if line>=0 and t>line+8:return 2,line,side,bumps,hop,t,st
  slow=slow+dt if v<1.5 and line<0 and t>delay+1 else 0.
  if slow>2:return 4,t,u,bumps,hop,t,st
 return 0,t,0.,bumps,hop,t,(x-X0)*C0+(y-Y0)*S0
LASTM,LENM=R.LAST-R.CALL,R.L-R.CALL
SEATS=np.load('work/plane-boxes.npz')['seats']                          # from the game's own code, see source/plane_code.py
def go(back,u,turn,v,delay,aim=.5,limit=110.,seat=0):return chase(W,M,TABLE,X0,Y0,C0,S0,PARK-R.CALL,LASTM,LENM,back,u,turn,v,delay,aim,limit,*SEATS[seat])
SPEED=(11.1,13.9,17.2,21.1,26.4,30.,36.)
LINES=np.linspace(-11,11,12);PACKS=(('close pack, 25 m either side',-25,25),('rivals up to 120 m ahead',0,120),('player far behind, rivals 120 to 260 m ahead',120,260))
D='../../data/';rows=lambda f:list(csv.DictReader(open(D+f,encoding='utf8')))
rule={r['Name']:float(r['Value']) for r in rows('race_rules.csv')};ty={r['Name']:float(r['TopSpeed']) for r in rows('race_types.csv')};riv=[(ty[r['Type']]*float(r['Pace']),float(r['Lane'])) for r in rows('race_rivals.csv')]
def pace(gap):
 """The game slows rivals far ahead of the player and helps those far behind. Speeds and paces come from data/race_*.csv."""
 k=min(max((abs(gap)-rule['PackNear'])/(rule['PackFar']-rule['PackNear']),0),1);k=k*k*(3-2*k);return rule['LevelPace']*(1-(rule['PackHold'] if gap>0 else -rule['PackHelp'])*k)
def job(j):
 kind,v=j[:2];g=np.random.default_rng(int(v*10)+7*len(j));kmh=round(v*3.6)
 if kind=='first':                                                      # the first racer passes the call itself, so the plane starts right in front of it
  aim=j[2];rs=[go(0,u,radians(a),v,0.,aim) for u in LINES for a in (-6,0,6)];b=[r for r in rs if r[0]==1];r_=[r[1] for r in rs if r[0] in(1,2)]
  return dict(test='first at the call, '+('aims for the door' if aim<1 else 'nobody steers'),kmh=kmh,runs=len(rs),drives_to_its_seat=len(b),over_the_line_but_flown_to_its_seat=sum(r[0]==2 for r in rs),late=sum(r[0]==3 for r in rs),stuck=sum(r[0] in(0,4) for r in rs),seconds_to_the_line=round(float(np.median(r_)),1) if r_ else None,seconds_until_it_sits=round(float(np.median([r[5]-r[1] for r in b])),1) if b else None,highest_bounce_m=round(max(r[4] for r in rs),2))
 if kind=='late':
  res=[(d,[go(0,u,0.,v,d,.45,seat=n%8) for n,u in enumerate((-8,-3,3,8),int(d))]) for d in np.arange(0,42,1.)];ok=[d for d,rs in res if all(r[0] in(1,2) for r in rs)];late=[r for d,rs in res for r in rs if r[0]==3]
  return dict(test='late at the call',kmh=kmh,runs=4*len(res),still_gets_in_up_to_s=max(ok) if ok else None,missed_it_and_drives_over_the_last_line=len(late),seconds_from_shut_door_to_last_line_at_most=round(max(r[5]-R.DOOR for r in late),1) if late else None,over_the_line_but_flown_to_its_seat=sum(r[0]==2 for d,rs in res for r in rs),stuck=sum(r[0] in(0,4) for d,rs in res for r in rs))
 name,lo_,hi_=PACKS[j[2]];n=80;me_in=me_late=all_in=nobody=stuck=flown=0       # whole races: the pack as the game spreads it
 for _ in range(n):
  gap=g.uniform(lo_,hi_,7);cars=[(0.,v,g.uniform(-6,6))]+[(d,v*m*pace(d+rule['PackLag']),l*5+g.uniform(-2.2,2.2)) for d,(m,l) in zip(gap,riv)];lead=min(-d/w for d,w,_ in cars);rs=[go(0,u,0.,w,-d/w-lead,.45) for d,w,u in cars];row=np.argsort([r[1] if r[0] in(1,2) else 999 for r in rs]);rs=[go(0,u,0.,w,-d/w-lead,.45,seat=int(np.flatnonzero(row==i)[0])) for i,(d,w,u) in enumerate(cars)]
  me_in+=rs[0][0] in(1,2);flown+=sum(r[0]==2 for r in rs);me_late+=rs[0][0]==3;all_in+=all(r[0] in(1,2) for r in rs);nobody+=not any(r[0] in(1,2) for r in rs);stuck+=sum(r[0] in(0,4) for r in rs)
 return dict(test='whole pack, '+name,kmh=kmh,races=n,player_gets_in=me_in,player_is_late=me_late,all_eight_get_in=all_in,nobody_gets_in=nobody,cars_flown_to_their_seat=flown,of_cars=8*n,stuck=stuck)
if __name__=='__main__':
 print('door closes %.1f s after the call'%R.DOOR);go(0,0.,0.,20.,0.)
 with Pool(4) as p:out=p.map(job,[('first',v,a) for v in SPEED for a in (.45,1.)]+[('late',v) for v in SPEED]+[('pack',v,k) for v in (17.2,21.1,26.4) for k in range(3)],1)
 for o in out:print(*['%s=%s'%k for k in o.items()])
 json.dump(out,open('boarding-results.json','w'),indent=1,ensure_ascii=False,default=float)
