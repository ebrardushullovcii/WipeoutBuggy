"""Redwater's ground as one height field: hard rims, sunken dune seas, mesas, hills with holes through them."""
from design import *
from scipy.ndimage import map_coordinates,gaussian_filter,grey_dilation,label
import json
Path('work').mkdir(exist_ok=True)
Y,X=np.mgrid[Y0:Y1+1,X0:X1+1].astype(float)
def ease(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rect(x,y,w,h):return np.maximum(abs(X-x)-w/2,abs(Y-y)-h/2)
def dist(q):return cKDTree(q).query(np.stack((X,Y),-1))[0]
def height(x,y):
 a,b=np.broadcast_arrays(x,y);return map_coordinates(Z,[b.ravel()-Y0,a.ravel()-X0],order=1,mode='nearest').reshape(a.shape)
def nearline(p,q):return dist(np.linspace(p,q,401))
D=dist(np.vstack(paths));R=dist(river);K=dist(mine)
G=dist(curve([(63,-34),(89,-7),(120,12),(159,14),(224,14),(267,14)]))
cross=nearline((0,-64),(0,59))
F=np.minimum.reduce([D,R,K,G,cross])
regions=[g.outside(X,Y) for g in groups]+[rect(x,y,8,8) for r,x,y,t,n in sites if not n]
pad=np.minimum.reduce(regions);town=np.maximum(np.maximum(town_box[0]-X,X-town_box[1]),np.maximum(town_box[2]-Y,Y-town_box[3]))
# ---- Hard ground: long swells, high enough to look down into the dunes
Z=9.4+2.1*np.sin(X*.036+Y*.014)+1.7*np.sin(.034*Y-.013*X)+ease(8,20,F)*2.4*np.sin(.112*X+.031*Y+.8)*np.sin(.106*Y-.027*X)
# ---- Dune seas. Long windward slopes that steepen up to a sharp crest, and a lee side to fly over.
lab,_=label(R>1.5);outside=lab!=lab[-Y0,-X0]
sea=np.where(outside,1.5-np.maximum(0,R-6)/26,9.);dune=np.zeros_like(Z);wsum=np.zeros_like(Z)
for i,(x,y,w,h) in enumerate(pockets):sea=np.where(outside,sea,np.minimum(sea,np.hypot((X-x)/w,(Y-y)/h)*(1+.09*np.sin(3*np.arctan2(Y-y,X-x)+i))))
for i,(x,y,deg,L) in enumerate(wind):
 t=radians(deg);u=(X-x)*cos(t)+(Y-y)*sin(t);v=(Y-y)*cos(t)-(X-x)*sin(t)
 p=((u+6*np.sin(v*.055+i)+2.5*np.sin(v*.13+2*i))/L+.31*i)%1.
 s=np.where(p<.64,-1+2*(p/.64)**1.45,1-2*(1-(1-np.clip((p-.64)/.36,0,1))**1.7))
 A=L*.107*(.78+.22*np.sin(v*2*pi/63+i*1.7));k=np.exp(-np.hypot(X-x,Y-y)/17.)+1e-30
 dune+=k*(SAND+.6-A*(1-s)-.6*(1-s)/2);wsum+=k
dune=np.clip(dune/wsum,-7.,SAND)
clear=np.minimum(np.minimum(F-8,pad-3),town-3)                         # firm shoulders beside roads, towers and the town
soft=ease(1.3,.92,sea)*ease(0,9,clear)
Z+=soft*(dune-Z)
Z+=1.5*np.exp(-((sea-1.34)/.085)**2)*ease(3,12,clear)                 # a raised rim: every shore of a sea is a launch
# ---- Mesas and buttes: cones, so any side is a way up. A bench half way gives you somewhere to land.
def cone(x,y,r,h,m=.54):
 d=np.hypot(X-x,Y-y)+1.3*np.sin(3*np.arctan2(Y-y,X-x)+x);return h-m*np.maximum(0,d-r)
rock=np.full_like(Z,-99.)
for x,y,r,h,b in mesas:
 rock=np.maximum(rock,cone(x,y,r,h)+.9*np.exp(-((np.hypot(X-x,Y-y)-r+1.5)/2.2)**2))
 if b:rock=np.maximum(rock,cone(x,y,r+(h-14)/.54+9,14.))
for x,y,r,h in buttes:rock=np.maximum(rock,cone(x,y,r,h,.48))
rock=np.where(clear>-6,rock,-99);Z=np.maximum(Z,rock-(1-ease(0,9,np.minimum(F-6,town)))*99)
# ---- The dry river: a banked racetrack dug into the hard ground
Z+=ease(31,8,R)*(np.minimum(Z,3.1+.7*np.sin(.047*X+.017*Y)+.035*np.clip(R,0,14)**1.6)-Z)
Z+=ease(26,5.5,D)*(np.maximum(3.6,gaussian_filter(Z,8))-Z)
Z+=ease(27,8,K)*(mine_hall[4]-Z);Z+=ease(20,7,G)*(np.maximum(4.,gaussian_filter(Z,7))-Z)
for a,b in (cannon,catch):Z+=ease(21,7,np.hypot(X-a,Y-b))*(float(height(a,b))-Z)
Z+=ease(34,20,np.hypot(X,Y))*(8.-Z);Z+=ease(22,8,cross)*(8.-Z)
Z+=ease(28,2,town)*ease(5,11,D)*(STREET-Z)
# ---- The long jump over the south flats
x,y,_=lips[1];u=X-x;v=abs(Y-y);h=11.;m=.44
k=ease(-48,-17,u)*ease(17,0,u)*ease(24,9,v)*ease(5,12,F)
Z+=k*(np.where(u<=0,h-10*m+.025*m*np.maximum(u+20,0)**2,h)-Z)
# ---- Level tower ground
levels=[float(height(g.x,g.y)) for g in groups]+[float(height(x,y)) for r,x,y,t,n in sites if not n]
levels=[max(4.2,min(q,13.)) for q in levels];levels[3]=11.0-.3
for _ in range(4):                                                    # neighbours never differ by more than a car can climb between them
 levels=[min([h]+[k+.42*float(edge[other<=0].min()) for other,k in zip(regions,levels) if other is not edge]) for edge,h in zip(regions,levels)]
for edge,level in zip(regions,levels):Z+=ease(15.,1.,edge)*(level-Z)
Z=gaussian_filter(Z,.7);Z+=ease(13,3,D)*(gaussian_filter(Z,5)-Z)
for edge,level in zip(regions,levels):Z[edge<=1.45]=level
# ---- No slope steeper than a car climbs, and tower ground stays as it is
fall=-.53*np.hypot(*np.mgrid[-1:2,-1:2])
def envelope(z):
 for k in range(60):
  c=grey_dilation(z,structure=fall)
  if np.max(c-z)<1e-5:break
  z=c
 return z
pinned=pad<=1.45;ceiling=-envelope(np.where(pinned,-Z,-999.));Z=np.minimum(ceiling,envelope(Z))
# ---- Banks up to the roofs, rounded at the top so a car stays on the roof instead of flying over it
for x0,x1,y0,y1,side,z in banks:
 run={'N':Y-y1,'S':y0-Y,'E':X-x1,'W':x0-X}[side];lat=np.maximum(0,np.maximum(x0-X,X-x1) if side in 'NS' else np.maximum(y0-Y,Y-y1))
 g=.47 if side=='S' else .38;c=g/.029;Z=np.where((run>-1.6)&(pad>1.45)&(D>7)&(R>8.5),np.maximum(Z,z-.1-np.where(run<c,.0145*np.maximum(0,run)**2,g*(run-c/2))-.62*lat),Z)

# ---- Round humps in the plaza: nothing flat round the tank
for a_,b_,R_ in [(-52,-39,12.),(-46,30,11.5),(19,44,9.7),(-38,-3,9.5),(78,0,9.5),(-27,-73,9.4),(27,-73,9.4),(46,-38,8.9)]:
 r_=np.hypot(X-a_,Y-b_)*12/R_;Z+=np.where(pinned,0,R_/12*np.interp(r_,[4.2,5.6,6.5,7.6,8.7,9.8,10.9,12],[2.28,2.28,1.84,1.33,.88,.5,.2,0]))
# ---- Crests across the river, clear of road crossings and arches
rolled=[]
for k in rollers:
 i=int(k*(len(river)-1));x,y=river[i];dx,dy=river[(i+3)%(len(river)-1)]-river[i-3];q=hypot(dx,dy);dx/=q;dy/=q
 if min(np.hypot(*(np.vstack(paths)-(x,y)).T).min(),np.hypot(*(mine-(x,y)).T).min(),min(hypot(x-a[0],y-a[1]) for a in arches)-3,hypot(x-200,y-14))<25:continue
 u=(X-x)*dx+(Y-y)*dy;v=abs((Y-y)*dx-(X-x)*dy);rolled.append((float(x),float(y)));Z+=np.where(pinned,0,2.7*np.clip(1-abs(u)/16.,0,1)**1.35*ease(15,8,v)*(np.hypot(X-x,Y-y)<30))
# ---- Natural arches: two hills with a slab of rock between them. The passage is a wide V, so its sides are ramps too.
for x,y,deg,w,l,crown,fl in arches:
 t=radians(deg);half=w/2;u=abs((X-x)*cos(t)+(Y-y)*sin(t));v=abs((Y-y)*cos(t)-(X-x)*sin(t));along=np.maximum(0,u-l/2)
 if fl is not None:Z=np.where(pinned,Z,Z+ease(24,6,along)*ease(half,half-9,v)*(fl-Z))
 hill=crown-.56*np.hypot(along,np.where(v<half,half-v,np.maximum(0,v-half-8)));Z=np.where(pinned,Z,np.maximum(Z,hill))
 below=crown+1.45*(1-(v/(half+6.5))**2)-.35-1.7-2.6*np.minimum(1,v/half)**4                 # underside of the slab
 Z=np.where((u<l/2+.6)&(v<half)&(below-Z<3.3)&~pinned,crown-.35,Z)                  # solid where the car wouldn't fit
 vs=np.linspace(0,half,601);room=crown+1.45*(1-(vs/(half+6.5))**2)-2.05-2.6*np.minimum(1,vs/half)**4-(crown-.56*(half-vs));v0=float(vs[room>3.3].max())
 w=np.maximum(v,v0);lip=crown+1.45*(1-(np.minimum(w,half+6)/(half+6.5))**2)-1.33;out=np.maximum(0,u-l/2-1.)
 Z=np.where((u>l/2-.6)&(v<half+6)&(v>v0-14)&~pinned&(x!=-92),np.maximum(Z,lip-.5*out-1.*np.maximum(0,v0-v)),Z)
# ---- The mine: hills against both long walls, so its roof is a runway
x,y,l,w,lo,hi=mine_hall;u=np.maximum(0,abs(X-x)-l/2);v=abs(Y-y);hill=hi-.5*np.hypot(u,np.maximum(0,v-w/2-5.5));hill=np.minimum(hill,Z+.5*np.maximum(0,D-6.5));Z=np.where((v<w/2-.4)|pinned,Z,np.maximum(Z,hill))
if not cones:                                                          # look for even, firm, open ground
 from design import cones
 want=(F>21)&(R>33)&(pad>15)&(town>24)&(soft<.02)&(abs(X)<250)&(abs(Y)<215);slope=np.hypot(*np.gradient(gaussian_filter(Z,3)));score=np.where(want,1-2.5*slope-abs(gaussian_filter(Z,5)-Z)*.3,-9)
 near=np.minimum.reduce([np.hypot(X-x,Y-y)-r for x,y,r,*_ in mesas]+[np.hypot(X-x,Y-y)-26 for x,y,*_ in arches]+[np.hypot(X-x,Y-y) for x,y in [cannon,catch]]);score=np.where((near>31)&~((abs(X-mine_hall[0])<62)&(abs(Y-mine_hall[1])<52)),score,-9)
 while len(cones)<9:
  j,i=np.unravel_index(score.argmax(),score.shape)
  if score[j,i]<.2:break
  cones.append((float(X[j,i]),float(Y[j,i])));score=np.where(np.hypot(X-X[j,i],Y-Y[j,i])<46,-9,score)
 print('cones',cones)
for a,b in cones:                                                    # fair ground under every tailings cone
 r=np.hypot(X-a,Y-b);m=r<13;P=np.c_[X[m]-a,Y[m]-b,np.ones(m.sum())];q=np.linalg.lstsq(P,Z[m],rcond=None)[0]
 Z+=ease(22,12.5,r)*ease(1.5,8,pad)*ease(6,11,D)*(q[0]*(X-a)+q[1]*(Y-b)+q[2]-Z)
# ---- Level ground under the lock, and a quay for the ferry at the end of every road. Slopes a car can climb lead down from them.
def level(x,y,deg,l,w,z,steep=.42):
 global Z
 c,s=cos(radians(deg)),sin(radians(deg));u=abs((X-x)*c+(Y-y)*s)-l/2;v=abs(-(X-x)*s+(Y-y)*c)-w/2;d=np.hypot(np.maximum(0,u),np.maximum(0,v));Z=np.where(pinned|(D<4)&(d>0),Z,np.clip(Z,z-steep*d,z+steep*d))
level(*gate,0,8,29,7.6)
rc,rs_=cos(radians(regatta[2])),sin(radians(regatta[2]));a_,b_=regatta_stand_at;regatta_stand=(regatta[0]+a_*rc-b_*rs_,regatta[1]+a_*rs_+b_*rc)
level(*regatta_stand,regatta[2],21,9.4,float(height(*regatta[:2]))+regatta[3])
level(*submarine[:3],33,13,submarine[3],.3);level(*catch,0,13,13,float(height(*catch)))
ferries=[]
for q,turn in zip(paths,ferry_turn):
 e=q[12]-q[0];a=degrees(atan2(e[1],e[0]))+turn;z=float(height(*q[0]));x,y=q[0]-19.5*np.array([cos(radians(a)),sin(radians(a))]);level(x,y,a,39,13,z);ferries.append((float(x),float(y),z,a))
slope=np.hypot(*np.gradient(Z))
# Sand is slow where it is painted as sand and lies low. Hard ground never dips under 1.7.
sandy=(soft>.5)&(Z<SAND+.1)&(rock<Z-.25);Z=np.where(sandy|(soft>.35),Z,np.maximum(1.75,Z))
# ---- Every bit of ground a car can reach is drivable: nothing steeper than 36 degrees, no sharp feet. The rule for all maps, see map-coast/source/steep.py
import sys as _sys;_sys.path.append(str(Path('../map-coast/source').resolve()))
import drivable
_wall=np.zeros(Z.shape,bool)
for _x,_y,_,_ in houses:_wall|=(abs(X-_x)<5.9)&(abs(Y-_y)<5.9)
_mx,_my,_ml,_mw,_,_=mine_hall;_hall=(abs(X-_mx)<_ml/2-3)&(abs(Y-_my)<_mw/2+2.5)
_keep=pinned|(D<4)|_hall|((abs((X-regatta_stand[0])*rc+(Y-regatta_stand[1])*rs_)<9.2)&(abs(-(X-regatta_stand[0])*rs_+(Y-regatta_stand[1])*rc)<3.7))|((abs(X-gate[0])<3.5)&(abs(Y-gate[1])<13.5))|(np.hypot(X-catch[0],Y-catch[1])<7)|(np.hypot(X-cannon[0],Y-cannon[1])<7)
for _x,_y,_z,_a in ferries+[(*submarine[:2],submarine[3],submarine[2])]:
 _c,_s=cos(radians(_a)),sin(radians(_a));_keep|=(abs((X-_x)*_c+(Y-_y)*_s)<17.5)&(abs(-(X-_x)*_s+(Y-_y)*_c)<6.2)
for _x,_y in cones:_keep|=np.hypot(X-_x,Y-_y)<12.6
for _x0,_x1,_y0,_y1,_side,_z in banks:                                      # the last metres of a bank in front of a roof
 _run={'N':Y-_y1,'S':_y0-Y,'E':X-_x1,'W':_x0-X}[_side];_q=X if _side in 'NS' else Y;_a,_b=(_x0,_x1) if _side in 'NS' else (_y0,_y1);_keep|=(_run>-.5)&(_run<7)&(_q>_a+.4)&(_q<_b-.4)
_old=Z.copy();Z,_moved=drivable.make(Z,X[0].astype(float),Y[:,0].astype(float),_keep,_wall,steep=.70,deep=-99.)
print('made drivable: %.0f m2 changed, up to %+.1f and %+.1f m'%((abs(_moved)>.05).sum(),_moved.max(),_moved.min()));slope=np.hypot(*np.gradient(Z))
labels=[g.name for g in groups]+['square %d'%i for i,q in enumerate(sites,1) if not q[-1]]
uneven=[(n,round(float(abs(Z[edge<=.75]-h).max()),2)) for n,edge,h in zip(labels,regions,levels) if abs(Z[edge<=.75]-h).max()>.001];assert not uneven,uneven
# ---- Paint: pale dunes, orange hardpan, red flanks, dark river, bright roads
C=np.zeros((*Z.shape,3))
def dye(c,w=1):C[:]+=np.asarray(w,float)[...,None]*(np.array(list(bytes.fromhex(c)))/255.-C)
dye('e67944');dye('ffad54',ease(5,16,Z)*.59);dye('eb9955',.35*(np.sin(Z*2.1)>.45))
dye('d35637',ease(.24,.46,slope));dye('ffbd69',ease(15,19,Z)*ease(.3,.15,slope))
dye('ffe69b',ease(.35,.62,soft)*(Z<SAND+.1)*(rock<Z-.25))
sandpaint=ease(.35,.62,soft)*(Z<SAND+.1)*(rock<Z-.25)
dye('eeac64',.85*ease(.12,.55,slope)*sandpaint);dye('eeac64',.35*ease(-3,-7,Z)*sandpaint);dye('fff0bd',.7*ease(2.2,3.2,Z)*sandpaint)     # dark lee sides, bright crests
band=np.sin(Z*1.55+.6*np.sin(X*.05)+.5*np.sin(Y*.06));flank=ease(.36,.46,slope)*(1-sandpaint)*(Z>3.4)                                       # layers of rock round every mesa
dye('b9432c',.85*ease(.35,.75,band)*flank);dye('f0935a',.75*ease(-.45,-.85,band)*flank)
dye('c66944',ease(16,9,R));dye('eb9955',ease(10,8,R));dye('eeaa5e',ease(8,5.8,np.minimum.reduce([K,G,cross])))
for x,y in rolled:dye('ffbd69',.8*ease(9,5,np.hypot(X-x,Y-y)))
dye('d95e34',ease(9,6,D));dye('ffbd69',ease(7,5.4,D));dye('ffdd8a',ease(1.8,.55,abs(D-5.8))*.69)
dye('f1ab60',ease(23,18,np.hypot(X,Y)));dye('ffbd69',ease(9,5,cross));dye('eeaa5e',ease(3,-1,town)*(pad>2))
def xyz(q):q=np.asarray(q);return np.c_[q,height(*q.T)]
def length(q):return np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
def fit(a,b):
 r=np.hypot(X-a,Y-b)<12;q=np.linalg.lstsq(np.c_[X[r]-a,Y[r]-b,np.ones(r.sum())],Z[r],rcond=None)[0];return (a,b,float(q[2]),float(q[0]),float(q[1]))
def flight(a,b,v,l):
 m=(float(height(a,b))-float(height(a-2.8,b)))/2.8;return float(height(a,b))+l*m-4.905*(1+m*m)*(l/(v/3.6))**2
def on(label,a,b):return (label,a,b,float(height(a,b))+.82)
loot=[on('Copper table',-117,10),on('Kiln table',111,54),('Mill roof',-48,-107,11.82),('Pay office',16,-131,10.02),on('Mine floor',-132,67),on('Red bend',-10,156),
 on('Lee dune',-160,-196),on('Sail rock',168,176),on('Cannon landing',*catch),on('North rim',-72,198),on('West wind',-256,-38),('Long jump',-12,-203,flight(-43,-203,95,31)+.82)]
plan=dict(extent=(X0,X1,Y0,Y1),rolled=rolled,barriers=barriers(),names=names,roads=[xyz(q).tolist() for q in paths],river=xyz(river).tolist(),mine=xyz(mine).tolist(),
 groups=[dict(vars(g),corners=g.corners(),h=levels[i]) for i,g in enumerate(groups)],sites=sites,houses=houses,wedges=wedges,bridges=bridges,arches=arches,mine_hall=mine_hall,cones=[fit(*q) for q in cones],
 ferries=ferries,regatta=regatta,regatta_stand=regatta_stand,submarine=submarine,gate=gate,cannon=cannon,catch=catch,lips=lips,mesas=mesas,resets=resets,loot=loot)
if __name__=='__main__':
 for q,n in zip(plan['roads'],names):
  q=np.array(q);print(n,'length',round(float(length(q)),1),'steepest over 4 m %.1f%%'%(100*float(np.max(abs(q[8:,2]-q[:-8,2])/np.linalg.norm(q[8:,:2]-q[:-8,:2],axis=1)))))
 print(len(rolled),'river crests');print('riverbed',round(float(length(xyz(river)))),'m, heights',Z.min().round(1),Z.max().round(1),'slow sand %.0f%%'%(100*sandy.mean()),'steeper than 30 deg %.1f%%'%(100*(slope>.58).mean()))
 for g,h in zip(groups,levels):print(' ',g.name,round(h,1),end='')
 np.savez('work/map.npz',z=Z.astype('f'),rgb=C.astype('f'),sandy=sandy);Path('work/map.json').write_text(json.dumps(plan));print()
