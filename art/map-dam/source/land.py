"""The dam's ground as one height field: high shores, a lake floor full of stone waves, the dam, islands and tower ground."""
from design import *
from scipy.ndimage import map_coordinates,gaussian_filter,grey_dilation
import json
Path('work').mkdir(exist_ok=True)
Y,X=np.mgrid[Y0:Y1+1,X0:X1+1].astype(float)
def ease(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rect(x,y,w,h):return np.maximum(abs(X-x)-w/2,abs(Y-y)-h/2)
def near(q):return cKDTree(q).query(np.stack((X,Y),-1),workers=4)[0]
def height(x,y):
 a,b=np.broadcast_arrays(x,y);return map_coordinates(Z,[b.ravel()-Y0,a.ravel()-X0],order=1,mode='nearest').reshape(a.shape)
def meet(a,b,k=8.):return np.maximum(a,b)+np.clip(k-abs(a-b),0,k)**2/(4*k)      # the higher of two shapes, with a rounded foot between them
D=near(np.vstack(paths));A=near(arrival);cross=near(np.linspace((0,-62),(0,56),240))
F=np.minimum.reduce([D,A,cross])
regions=[g.outside(X,Y) for g in groups]+[rect(x,y,8,8) for r,x,y,t,n in sites if not n]
pad=np.minimum.reduce(regions);town=np.maximum(np.maximum(town_box[0]-X,X-town_box[1]),np.maximum(town_box[2]-Y,Y-town_box[3]))
E=np.hypot((X-lake[0])/lake[2],(Y-lake[1])/lake[3])                    # 1 is the shore of the full lake
rad=np.hypot(X-OX,Y-OY);S=np.where(Y<OY+60,rad-RAD,-200.);ANG=np.degrees(np.arctan2(X-OX,OY-Y))
downstream=S>0
# ---- The bed of the lake drops by one stage after another, the shores stay dry
B=np.interp(E,[0,.2,.36,.58,.8,.985,1.13,1.4],[3.6,4.4,6.3,11.,16.,20.3,24.4,26.2]);B=np.where(downstream,25.5,B)
land_=ease(.93,1.12,E)
# ---- Long rolling waves everywhere: a slow climb, a sharp crest and a lee side to fly over
roll=np.zeros_like(B);wsum=np.zeros_like(B)
for i,(x,y,deg,L) in enumerate(wind):
 t=radians(deg);u=(X-x)*cos(t)+(Y-y)*sin(t);v=(Y-y)*cos(t)-(X-x)*sin(t)
 p=((u+6*np.sin(v*.055+i)+2.5*np.sin(v*.13+2*i))/L+.31*i)%1.
 s=np.where(p<.64,-1+2*(p/.64)**1.45,1-2*(1-(1-np.clip((p-.64)/.36,0,1))**1.7))
 a=L*.098*(.78+.22*np.sin(v*2*pi/63+i*1.7));k=np.exp(-np.hypot(X-x,Y-y)/17.)+1e-30
 roll+=k*a*s;wsum+=k
roll/=wsum
clear=np.minimum(np.minimum(F-8,pad-3),town-3)
Z=B+roll*ease(0,10,clear)
low=np.where(downstream|(E>1.02),20.7,2.4);Z=low+np.where(Z-low>1.5,Z-low,1.5*np.exp(np.clip((Z-low-1.5)/1.5,-9,0)))      # nothing on land dips under the full lake
# ---- Islands and hills: cones, so any side is a way up
def cone(x,y,r,h,m=.53):
 d=np.hypot(X-x,Y-y)+1.3*np.sin(3*np.arctan2(Y-y,X-x)+x);return h-m*np.maximum(0,d-r)
rock=np.full_like(Z,-99.)
for x,y,r,h,b in mesas:
 rock=np.maximum(rock,cone(x,y,r,h)+.9*np.exp(-((np.hypot(X-x,Y-y)-r+1.5)/2.2)**2))
 if b:mid=max(21.4,h-9);rock=np.maximum(rock,cone(x,y,r+(h-mid)/.53+8,mid))
for x,y,r,h in buttes:rock=np.maximum(rock,cone(x,y,r,h,.48))
x,y,r,h,f=plug;d=np.hypot(X-x,Y-y);rock=np.maximum(rock,cone(x,y,r+3,h,.5)+1.1*np.exp(-((d-r-1)/2.6)**2))
Z=np.maximum(Z,rock-(1-ease(0,9,np.minimum(F-6,town)))*99)
Z=np.where(d<r+1,np.minimum(Z,np.maximum(f,h+.4-.5*(r-d))),Z)          # the funnel
# ---- The dam: a smooth foot, a wide road on top, openings you drive through
wall=CREST-.5*np.maximum(0,-S-HALF)-.53*np.maximum(0,S-HALF)+.5*np.exp(-((abs(S)-HALF+1.2)/1.6)**2)
Z=np.where(S>-90,meet(Z,wall),Z)
for g in gates:
 v=abs(np.radians(ANG-g)*rad);along=np.maximum(0,abs(S)-GATE_L/2);inside=v<GATE_W/2+22
 cut=CREST-.53*np.maximum(0,GATE_W/2-v);cut=np.maximum(cut,CREST-.53*GATE_W/2-.0)
 sill=np.where(downstream,25.,24.5);cut=np.maximum(sill,cut-.30*along)                                     # a wide V that falls away on both sides
 Z=np.where((v<GATE_W/2)&(abs(S)<95),np.minimum(Z,np.maximum(cut,np.minimum(Z,sill))),Z)
 below=CREST+1.45*(1-(v/(GATE_W/2+6.5))**2)-2.05-2.6*np.minimum(1,v/(GATE_W/2))**4                    # underside of the bridge
 Z=np.where((abs(S)<GATE_L/2+.6)&(v<GATE_W/2)&(below-Z<3.3),CREST-.35,Z)                                # solid where the car wouldn't fit
# ---- Tongue of land to the first roof, and level town streets
(a,b),(c,e),w,h=spit;d=np.hypot(X-a,Y-np.clip(Y,b,e));Z=np.maximum(Z,np.where(Y<=93,h-.5*np.maximum(0,d-w),-9))
Z=np.maximum(Z,np.where((Y>40)&(Y<=92),24.-.5*np.maximum(0,abs(X+16)-10),-9))                         # firm ground between the two ramps
Z+=ease(20,2,town)*ease(5,11,D)*(STREET-Z)*np.where((abs(X-a)<w+18)&(Y<92),0,1)
# ---- The sandbar, 0.9 m above the full lake
(a,b),(c,e),w,h=sandbar;t=np.clip(((X-a)*(c-a)+(Y-b)*(e-b))/((c-a)**2+(e-b)**2),0,1);Z=np.where(Y>150,np.maximum(Z,h-.5*np.maximum(0,np.hypot(X-a-t*(c-a),Y-b-t*(e-b))-w)),Z)
# ---- Roads, the tank's hill and the way in from the race
start=[5.8 if i==3 else 10.8 if i==2 else 15.8 if i==1 else 20.8 for i in range(4)]
for i,q in enumerate(paths):
 di,k=cKDTree(q).query(np.stack((X,Y),-1),workers=4);s=k/(len(q)-1)
 target=np.interp(s,[0,.05,.88,1],[start[i],start[i]+.2,25.7,26.])+1.1*np.sin(s*pi*5+i)*ease(.07,.2,s)*ease(.93,.8,s)
 m=ease(36 if i==3 else 24,16 if i==3 else 6,di)*np.where(di<=D+.01,1,0);Z+=m*(np.maximum(target,start[i])-Z)
Z+=ease(20,7,A)*(np.where(abs(S)<60,Z,np.maximum(21.4,gaussian_filter(Z,7)))-Z)*ease(6,16,D)
r=np.hypot(X-kingpool[0],Y-kingpool[1]);Z+=ease(kingpool[2]+16,kingpool[2]-4,r)*ease(10,22,D)*(kingpool[3]-Z)
Z+=ease(34,20,np.hypot(X,Y))*(26.-Z);Z+=ease(22,8,cross)*(26.-Z)
for a,b,q in ((*catch,9),(*pond,9),(*wheel,15),(*bigplug,9)):Z+=ease(q+13,q,np.hypot(X-a,Y-b))*(float(height(a,b))-Z)      # level ground; the shrines from art/finds bring their own pond, hill and wheel
# ---- A ledge half way down the dam's back. You only see it from below
a=np.radians(ANG-cartwheel[0])*rad;m=ease(17,11,abs(a))*ease(10,6,abs(S-cartwheel[1]));Z+=m*(CREST-.53*(cartwheel[1]-HALF)+1.-Z)
# ---- Level ground for the landmarks
marks=[]
for name,x,y,z,turn in landmarks:
 if name in feet:
  t=radians(turn);u=(X-x)*cos(t)+(Y-y)*sin(t);v=(Y-y)*cos(t)-(X-x)*sin(t);a,b,c,e=feet[name];q=np.hypot(np.maximum(0,np.maximum(a-u,u-b)),np.maximum(0,np.maximum(c-v,v-e)));z=float(np.median(Z[q<=0])) if z is None else z;Z+=ease(11,.5,q)*ease(6,10,D)*(z-Z)
 marks.append((name,x,y,round(z,2),turn))
# ---- Level tower ground, always above the water of the stage it belongs to
least=[21.2,21.2,16.2,11.2,6.4]
levels=[float(height(g.x,g.y)) for g in groups]+[float(height(x,y)) for r,x,y,t,n in sites if not n]
need=[max(least[r] for r in g.routes) for g in groups]+[least[r] for r,x,y,t,n in sites if not n];need[7]=21.2;need[9]=9.5
spots=[(g.x,g.y) for g in groups]+[(x,y) for r,x,y,t,n in sites if not n];roadside=cKDTree(np.vstack(paths));along=np.vstack(paths)
for k,q in enumerate(spots):                                           # beside a road, tower ground is as high as the road
 far,i=roadside.query(q);levels[k]+=float(ease(38,24,far))*(float(height(*along[i]))-levels[k])
levels=[max(n,min(q,28.5)) for q,n in zip(levels,need)]
for _ in range(4):levels=[min([h]+[k+.42*float(edge[other<=0].min()) for other,k in zip(regions,levels) if other is not edge]) for edge,h in zip(regions,levels)]
for edge,level in zip(regions,levels):Z+=ease(15.,1.,edge)*(level-Z)
Z=gaussian_filter(Z,.7);Z+=ease(13,3,D)*(gaussian_filter(Z,5)-Z)
for edge,level in zip(regions,levels):Z[edge<=1.45]=level
# ---- No slope steeper than a car climbs, and tower ground stays as it is
fall=-.53*np.hypot(*np.mgrid[-1:2,-1:2])
def envelope(z):
 for k in range(70):
  c=grey_dilation(z,structure=fall)
  if np.max(c-z)<1e-4:break
  z=c
 return z
pinned=pad<=1.45;ceiling=-envelope(np.where(pinned,-Z,-999.));Z=np.minimum(ceiling,envelope(Z))
# ---- Banks up to the roofs, rounded at the top so a car stays on the roof
for x0,x1,y0,y1,side,z in banks+fronts:
 run={'N':Y-y1,'S':y0-Y,'E':X-x1,'W':x0-X}[side];lat=np.maximum(0,np.maximum(x0-X,X-x1) if side in 'NS' else np.maximum(y0-Y,Y-y1))
 g=.38;c=g/.029;Z=np.where(((run>-1.6)|(lat>1))&(pad>1.45)&(D>7),np.maximum(Z,z-.1-np.where(run<c,.0145*np.maximum(0,run)**2,g*(run-c/2))-.6*np.hypot(lat,np.maximum(0,-1.6-run))),Z)
# ---- Shoulders at both ends of every bridge, level with the edge of its deck, so a car rolls up onto it
under=lambda v:CREST+1.45*(1-(v/(GATE_W/2+6.5))**2)-2.05-2.6*np.minimum(1,v/(GATE_W/2))**4-(CREST-.53*(GATE_W/2-v))      # room between the opening's side and the deck
vs=np.linspace(0,GATE_W/2,601);v0=float(vs[under(vs)>3.3].max())
for g in gates:
 v=abs(np.radians(ANG-g)*rad);w=np.maximum(v,v0);lip=CREST+1.45*(1-(np.minimum(w,GATE_W/2+6)/(GATE_W/2+6.5))**2)-1.33
 out=np.maximum(0,abs(S)-GATE_L/2-1.);Z=np.where((abs(S)>GATE_L/2-.6)&(v<GATE_W/2+6)&(v>v0-14)&(Y<OY),np.maximum(Z,lip-.5*out-1.*np.maximum(0,v0-v)),Z)
# ---- The first row of houses holds back the tongue of land, so the street behind it is level
v=Y-np.where(X>-16,SHIFT,0);Z=np.where((X>-75.6)&(X<11.6)&(v>=98)&(v<=141)&(D>7),np.minimum(Z,STREET+.45*np.maximum(0,np.maximum(-70-X,X-6))),Z)
x0,x1,y0,y1,h=chute;k=ease(y0-27,y0-21,Y)*((X>x0)&(X<x1)&(Y<y1+3));Z+=k*(np.interp(Y,[y0-24,y0,y1],[h+2.2,h,STREET])-Z)
# ---- Round humps, 2.3 m high. They throw you whichever way you come
for a,b,R in rounds:r=np.hypot(X-a,Y-b)*12/R;Z+=np.where(pinned,0,R/12*np.interp(r,[4.2,5.6,6.5,7.6,8.7,9.8,10.9,12],[2.28,2.28,1.84,1.33,.88,.5,.2,0]))
# ---- Rollers across the crest road
for a in humps:
 u=np.radians(ANG-a)*rad;Z+=np.where((abs(S)<HALF+8)&(Y<OY),2.6*np.clip(1-abs(u)/16.,0,1)**1.35*ease(HALF+7,HALF-3,abs(S)),0)
slope=np.hypot(*np.gradient(Z))
if not cones:                                                          # kickers on open land, stranded barges on the open lake floor
 stand=np.minimum.reduce([np.hypot(X-x,Y-y)-r-(h-22)/.53 for x,y,r,h,*_ in mesas+buttes]+[np.hypot(X-plug[0],Y-plug[1])-60]+[np.hypot(X-kingpool[0],Y-kingpool[1])-26]+[np.hypot(X-q[0],Y-q[1])-14 for q in (catch,pond,wheel,duck,bigplug)])
 for out,want,n,gap in ((cones,(E>1.12)&(F>28)&(pad>15)&(town>24)&(stand>14)&((S<-62)|(S>66)),11,58),(barges,(E<.8)&(F>44)&(pad>17)&(town>30)&(stand>24)&(Y<318),6,70)):
  q=gaussian_filter(Z,5);score=np.where(want&(abs(X)<366)&(Y>-310)&(Y<316),1-1.6*np.hypot(*np.gradient(q))-abs(q-Z)*.12,-9)
  while len(out)<n:
   j,i=np.unravel_index(score.argmax(),score.shape)
   if score[j,i]<-2:break
   out.append((float(X[j,i]),float(Y[j,i])));score=np.where(np.hypot(X-X[j,i],Y-Y[j,i])<gap,-9,score)
 print('cones',cones);print('barges',barges)
fits=[]
for i,(a,b) in enumerate(cones+barges):                                # fair ground under everything that throws you
 R=13. if i<len(cones) else 24.;r=np.hypot(X-a,Y-b);m=r<R;q=np.linalg.lstsq(np.c_[X[m]-a,Y[m]-b,np.ones(m.sum())],Z[m],rcond=None)[0];q[:2]*=min(1,.16/max(1e-6,hypot(q[0],q[1])))
 Z+=ease(R+10,R-.5,r)*ease(1.5,8,pad)*ease(6,11,D)*(q[0]*(X-a)+q[1]*(Y-b)+q[2]-Z);fits.append((a,b,float(q[2]),float(q[0]),float(q[1])))
Z=np.maximum(Z,1.8)
# ---- All ground a car can reach is drivable, the lake floor included: nothing too steep, no sharp feet. The rule for every map, measured by map-coast/source/steep.py
import drivable
def side_run(x0,x1,y0,y1,side):
 """Metres in front of a roof's edge, and whether that is in front of the roof and not beside it."""
 ns=side in 'NS';q=X if ns else Y;a,b=(x0,x1) if ns else (y0,y1);return {'N':Y-y1,'S':y0-Y,'E':X-x1,'W':x0-X}[side],(q>a+.4)&(q<b-.4)
indoors=np.zeros(Z.shape,bool);keep=pinned|(D<4)|((A<3)&(abs(S)>32))|(cross<4)|(np.hypot(X,Y)<20)|((abs(S)<5)&(Y<OY))|((abs(X-(chute[0]+chute[1])/2)<.6)&(Y>chute[2]-16)&(Y<chute[3]-2))
for x,y,_,_ in houses:indoors|=(abs(X-x)<5.9)&(abs(Y-y)<5.9)
banks_=np.zeros(Z.shape,bool)
for g in gates:                                                        # under each bridge the passage stays, and what the deck hides counts as indoors
 v=abs(np.radians(ANG-g)*rad);deck_=(v<GATE_W/2)&(abs(S)<GATE_L/2-.6);hid=deck_&(Z>CREST-.6);indoors|=hid;keep|=deck_&~hid&(v<v0-2)&((abs(S)<GATE_L/2-4)|(v<v0-9))|((v>v0-.2)&(v<GATE_W/2+7)&(abs(S)<GATE_L/2+np.where((abs(g)<30)&(S<0),.4,1.2))&(Y<OY));banks_|=(v<46)&(abs(S)<44)&(Y<OY)      # the shoulders stay level with the deck
for x,y in cones:keep|=np.hypot(X-x,Y-y)<12.6
for x,y in barges:keep|=np.hypot(X-x,Y-y)<19
for a,b,q in ((*catch,8),(*pond,8),(*wheel,14),(*bigplug,8)):keep|=np.hypot(X-a,Y-b)<q
for name,x,y,z,turn in marks:
 if name in feet:t=radians(turn);u=(X-x)*cos(t)+(Y-y)*sin(t);v=(Y-y)*cos(t)-(X-x)*sin(t);a,b,c,e=feet[name];keep|=(u>a)&(u<b)&(v>c)&(v<e)
for x0,x1,y0,y1,side,z in banks+fronts:run,front=side_run(x0,x1,y0,y1,side);keep|=(run>-.5)&(run<7)&front                # the last metres before a roof
gx_,gy_=X[0].astype(float),Y[:,0].astype(float);raw=Z.copy()
Z,_=drivable.make(Z,gx_,gy_,(keep|banks_)&~indoors,indoors,steep=.66,deep=-99.)
Z,_=drivable.make(Z,gx_,gy_,(keep|~banks_)&~indoors,indoors,steep=.74,deep=-99.)                    # beside a bridge as steep as the rule allows: the flatter the bank, the wider the strip where the deck's end is in the way
moved=Z-raw;slope=np.hypot(*np.gradient(Z))
print('made drivable: %.0f m2 changed, up to %+.1f and %+.1f m'%((abs(moved)>.05).sum(),moved.max(),moved.min()))
labels=[g.name for g in groups]+['square %d'%i for i,q in enumerate(sites,1) if not q[-1]]
uneven=[(n,round(float(abs(Z[edge<=.75]-h).max()),2)) for n,edge,h in zip(labels,regions,levels) if abs(Z[edge<=.75]-h).max()>.001];assert not uneven,uneven
# ---- Paint: green shores, a pale tide mark for every stage, a blue-green lake floor, light concrete
C=np.zeros((*Z.shape,3))
def dye(c,w=1):C[:]+=np.asarray(w,float)[...,None]*(np.array(list(bytes.fromhex(c)))/255.-C)
dye('97c060');dye('c5dc44',.75*ease(24,31,Z));dye('53a938',ease(.2,.42,slope));dye('c5dc44',.5*ease(33,37,Z))
bed=ease(20.6,19.6,Z)*(~downstream);dye('23855a',bed);dye('97c060',.65*bed*ease(.25,.05,slope));dye('2f9c86',.75*bed*ease(12,3,Z))
for L in LEVELS[:4]:dye('ffe6b0',.8*np.exp(-((Z-L-.2)/.42)**2)*(~downstream)*(S<-60))
dam=ease(1.5,.2,Z-wall)*(abs(S)<78)*(wall>25);dye('d9d2c4',dam);dye('b9b3a8',dam*(abs((CREST-Z)%5-2.5)<.35)*(abs(S)>HALF+1));dye('f3b53a',dam*(abs(abs(S)-HALF+1)<.9))
for g in gates:v=abs(np.radians(ANG-g)*rad);m=(v<GATE_W/2)&(abs(S)<46);dye('d9d2c4',m*1.);dye('ef8a3c',m*(abs(v-GATE_W/2+2)<1.3))
for a in humps:dye('ef8a3c',.9*((abs(np.radians(ANG-a)*rad)%5<2.5)&(abs(np.radians(ANG-a)*rad)<11)&(abs(S)<HALF-2)))
d=np.hypot(X-plug[0],Y-plug[1]);dye('d9d2c4',1.*(d<plug[2]+4));dye('17314a',ease(plug[2],4,d));dye('ff4fa0',1.*(abs(d-plug[2]-2)<1.5))
dye('de8a47',ease(9,6,D));dye('ffca79',ease(7,5.4,D));dye('ffe6a0',ease(1.8,.55,abs(D-5.8))*.7)
dye('df915b',ease(8,5.5,np.minimum(A,cross))*(D>6)*.85);dye('ffca79',ease(23,18,np.hypot(X,Y)));dye('ebc968',ease(3,-1,town)*(pad>2))
def xyz(q):q=np.asarray(q);return np.c_[q,height(*q.T)]
def length(q):return np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
def on(label,a,b,up=.82):return (label,a,b,float(height(a,b))+up)
def flight(deg,s0,v,l):                                                 # height of a car l metres past the lip at s0
 p=on_dam(deg,s0);q=on_dam(deg,s0-2.8);z=float(height(*p));m=(z-float(height(*q)))/2.8;return z+l*m-4.905*(1+m*m)*(l/(v/3.6))**2
long_=on_dam(6,HALF+34)
loot=[on('West lookout',-325,165),on('Drowned island',-236,232),on('Lonely island',-38,238),('First roof',-64,98,25.52),('Last roof',-58,146,21.92),on('Plughole rim',212,238),
 on('Under the bridge',*on_dam(20)),('Over the bridge',*on_dam(-44),CREST+2.27),on('Plughole landing',*catch),on('East lookout',290,62),on('Far shore',302,205),('Long jump',*long_,flight(6,HALF-1,95,35)+.82)]
hoops=[]
for l in (6,13,20,27,34):q=on_dam(leap,HALF+l);hoops.append((*q,flight(leap,HALF-1,66,l+1)+1.2,l))
KP=np.array(king);kt=np.r_[0,np.cumsum(np.linalg.norm(np.diff(KP,axis=0),axis=1))];kingline=np.vstack([CubicSpline(kt,KP)(np.linspace(0,kt[-1],160)),xyz(paths[3])])
import finale;rideline=finale.path(height)
# ---- Trees: dense groves on dry land, clear of roads, towers, kickers, landings, the dam and the last ride
rt=np.random.default_rng(12);keep=[(q[1],q[2],26.) for q in marks]+[(x,y,30.) for x,y in cones]+[(x,y,R+16) for x,y,R in rounds]+[(x,y,34.) for x,y in barges]+[(*q,24.) for q in (catch,pond,wheel,duck,bigplug)]+[(x,y,14.) for _,x,y,_,_ in sites]+[(q[1],q[2],12.) for q in loot]+[(x,y,9.) for x,y,_ in resets];rideway=cKDTree(rideline[:,:2]);allroad=cKDTree(np.vstack(paths+[arrival]));trees=[]
for gx_,gy_,n,R in groves+[(None,None,edge_trees,0)]:
 got=0
 for _ in range(n*80):
  if got>=n:break
  a,q=rt.uniform(0,2*pi),R*sqrt(rt.random());side=rt.integers(3);w=rt.uniform(.6,4.4)
  x,y=(gx_+q*cos(a),gy_+q*sin(a)) if gx_ is not None else (X0+w,rt.uniform(Y0+3,Y1-14)) if side==0 else (X1-w,rt.uniform(Y0+3,Y1-14)) if side==1 else (rt.uniform(X0+3,X1-3),Y0+w);s_=hypot(x,y-OY)-RAD
  if allroad.query((x,y))[0]<15 or rideway.query((x,y))[0]<15 or -66<s_<62 or float(height(x,y))<20.8 or any(hypot(x-u,y-v)<c for u,v,c in keep) or any(hypot(x-t[1],y-t[2])<5.6 for t in trees) or any(hypot(x-m[0],y-m[1])<m[2]+4 for m in mesas+buttes):continue
  kind=['MapleRed','MapleGold','Birch','Fir'][int(rt.choice(4,p=[.32,.32,.24,.12]))];trees.append((kind,round(x,2),round(y,2),round(float(height(x,y)),2),round(float(rt.uniform(.85,1.3)),2),round(float(rt.uniform(0,6.28)),2)));got+=1
print(len(trees),'trees')
byroad=[cKDTree(q) for q in paths];served=[(1+int(np.argmin([t.query((x,y))[0] for t in byroad])),x,y,t_,n) for _,x,y,t_,n in sites]
plan=dict(extent=(X0,X1,Y0,Y1),barriers=barriers(),names=names,roads=[xyz(q).tolist() for q in paths],arrival=xyz(arrival).tolist(),crest=xyz(crest).tolist(),
 groups=[dict(vars(g),corners=g.corners(),h=levels[i]) for i,g in enumerate(groups)],sites=served,houses=houses,wedges=wedges,bridges=bridges,
 cones=fits[:len(cones)],barges=fits[len(cones):],gates=[(*on_dam(g),g) for g in gates],gate_size=(GATE_W,GATE_L,CREST),gate=gate,plug=plug,catch=catch,flight_seconds=FLIGHT,lips=lips,mesas=mesas,resets=resets,loot=loot,
 levels=LEVELS,from_wave=FROM_WAVE,wave_height=WAVE_HEIGHT,duck=duck,pond=pond,wheel=wheel,castle=castle,hoops=hoops,leap=(*on_dam(leap,HALF-1),leap),cartwheel=on_dam(*cartwheel),king=kingline.tolist(),ride=rideline.tolist(),kingpool=kingpool,bigplug=(*bigplug,float(height(*bigplug))),trees=trees,square=square,roofboat=roofboat,street=STREET,rounds=rounds,landmarks=marks)
if __name__=='__main__':
 for q,n in zip(plan['roads'],names):
  q=np.array(q);print(n,'length',round(float(length(q)),1),'from %.1f to %.1f, lowest %.1f'%(q[0,2],q[-1,2],q[:,2].min()),'steepest over 4 m %.1f%%'%(100*float(np.max(abs(q[8:,2]-q[:-8,2])/np.linalg.norm(q[8:,:2]-q[:-8,:2],axis=1)))))
 print('heights',Z.min().round(1),Z.max().round(1),'steeper than 30 deg %.1f%%'%(100*(slope>.58).mean()))
 for L,w in zip(LEVELS,FROM_WAVE):print('  wave %d: lake at %g, dry land %.0f%% of the map'%(w,L,100*(Z>L).mean()))
 for g,h in zip(groups,levels):print(' ',g.name,round(h,1),end='')
 np.savez('work/map.npz',z=Z.astype('f'),rgb=C.astype('f'));Path('work/map.json').write_text(json.dumps(plan));print()
