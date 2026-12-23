"""The playground's ground, on top of the finished tower layout. Runs inside roundland.py.

Everything the game's rules stand on keeps its height: tower squares, foundations, roads and their paths
(apart from one crest on road 1), the tank, the gorge and its ways out."""
import playplan as pp
# Blender's Python has no SciPy, so these few helpers are plain NumPy.
def _pchip(xs,ys):
 """Smooth curve through points that never overshoots them."""
 xs,ys=np.array(xs,float),np.array(ys,float);h=np.diff(xs);d=np.diff(ys)/h;m=np.zeros(len(xs))
 for k in range(1,len(xs)-1):
  if d[k-1]*d[k]>0:a,b=2*h[k]+h[k-1],h[k]+2*h[k-1];m[k]=(a+b)/(a/d[k-1]+b/d[k])
 def end(h0,h1,d0,d1):
  e=((2*h0+h1)*d0-h0*d1)/(h0+h1);return 0. if e*d0<=0 else 3*d0 if d0*d1<=0 and abs(e)>3*abs(d0) else e
 m[0],m[-1]=end(h[0],h[1],d[0],d[1]),end(h[-1],h[-2],d[-1],d[-2])
 def f(q):
  k=np.clip(np.searchsorted(xs,q,'right')-1,0,len(h)-1);t=(q-xs[k])/h[k];s=1-t
  return ys[k]*(1+2*t)*s*s+m[k]*h[k]*t*s*s+ys[k+1]*t*t*(3-2*t)+m[k+1]*h[k]*t*t*(t-1)
 return f
def _sample(f,j,i):
 """Bilinear value of a grid at fractional rows j and columns i."""
 j,i=np.clip(j,0,f.shape[0]-1),np.clip(i,0,f.shape[1]-1);a,b=np.minimum(j.astype(int),f.shape[0]-2),np.minimum(i.astype(int),f.shape[1]-2);v,u=j-a,i-b
 return (f[a,b]*(1-u)+f[a,b+1]*u)*(1-v)+(f[a+1,b]*(1-u)+f[a+1,b+1]*u)*v
def _far(mask):
 """Distance of every true cell to the nearest false one."""
 f=np.where(mask,1e9,0.).astype('f4')
 for _ in (0,1):
  n=f.shape[1];k=np.arange(n,dtype='f4');q=(k[:,None]-k[None])**2;f=np.stack([(row[None]+q).min(1) for row in f]).T
 return np.sqrt(f)
def _most(f):
 """Largest of each cell and its eight neighbours."""
 for ax in (0,1):f=np.maximum(f,np.maximum(np.roll(f,1,ax),np.roll(f,-1,ax)))
 return f
tower_ground=(gx,gy,H)
# More sea all round, in 2 m steps, so each ship has a sandbank to land on.
_w,_s=np.arange(-364,-272,2),np.arange(-156,-126,2);_gx=np.r_[_w,gx,np.arange(274,375,2)];_gy=np.r_[_s,gy,np.arange(328,437,2)]
_px=(len(_w),len(_gx)-len(_w)-len(gx));_py=(len(_s),len(_gy)-len(_s)-len(gy));_shape=H.shape
for _k,_v in list(globals().items()):
 if isinstance(_v,np.ndarray) and _v.shape==_shape and not _k.startswith('_'):globals()[_k]=np.pad(_v,(_py,_px),'edge')
gx,gy=_gx,_gy;x,y=np.meshgrid(gx,gy)
N=noise(x,y);M=noise(x*.23,y*.23);Q=noise(x*3,y*3);outer=np.maximum(abs(x),abs(y-100)+46)
before=H.copy()
def at(field,a,b):
 i=min(len(gx)-2,max(0,int(np.searchsorted(gx,a,'right'))-1));j=min(len(gy)-2,max(0,int(np.searchsorted(gy,b,'right'))-1))
 t=(a-gx[i])/(gx[i+1]-gx[i]);u=(b-gy[j])/(gy[j+1]-gy[j])
 return float(mix(mix(field[j,i],field[j,i+1],t),mix(field[j+1,i],field[j+1,i+1],t),u))
def height(a,b):return at(H,a,b)
def box(x0,x1,y0,y1):
 """Metres outside a rectangle, zero inside."""
 return np.hypot(np.maximum(0,np.maximum(x0-x,x-x1)),np.maximum(0,np.maximum(y0-y,y-y1)))
def smax(a,b,k):return np.maximum(a,b)+np.maximum(0,k-abs(a-b))**2/(4*k)
def smin(a,b,k):return -smax(-a,-b,k)
gorge=smooth(20,15,abs(x-1.5))*smooth(-53,-50,y)*smooth(18,13,y)
keep=np.maximum(smooth(9,6.5,D)*(D<20),smooth(3.2,1.7,pad))        # roads and tower ground
# ---- Neighborhoods: level streets in a hollow, so the roofs line up with the hills around
for x0,x1,y0,y1 in pp.hollows:
 w=np.maximum(0,box(x0,x1,y0,y1)-4)
 H=mix(H,smin(smax(H,pp.STREET-.3*w,1.2),pp.STREET+.42*w,1.2),(1-keep)*smooth(60,40,w))
 H=np.where(w<=0,mix(H,pp.STREET+.03*N,1-keep),H)
# ---- The four big launches: wider, and a slope you can also climb from behind
for label,a,b,dx,dy,l,h in stunts:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy);foot=pp.STREET if 'Loft' in label else -.3
 line=np.where(t<=1,profile([(-39,h-.9,0),(-19,h-1.15,0),(-10,h-.46,.19),(0,h+3.45,.49),(1,h+3.69,0),(7,h-3,0)],np.minimum(t,1)),np.maximum(h+3.62-.62*(t-1),foot))
 wide=smooth(24,8.5,w+.42*M)*smooth(-38,-19,t)*(t<22)*(1-keep)
 H=np.where(t<=1,mix(H,line+.02*N,wide),np.maximum(H*(wide<=0)+mix(H,line,wide)*(wide>0),0*H+np.where(wide>0,-9,H)))
 if 'Key' in label:
  r=np.hypot(t-l,w)                                                    # the islands get a beach all round
  H=np.where((t>13)&(r<40),smax(H,h-.44*np.maximum(0,r-7.5)+.08*N,.6),H)
# ---- Smaller crests get room to miss the middle
crests=[(66,191,0,1),(-157,99,1,0),(-101,1,1,0),(170,92,0,1),(-33,200,-1,0)]
for a,b,dx,dy in crests:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy)
 H=H+profile([(-17,0,0),(-7,.7,.23),(0,3.15,.4),(1,3.36,0),(12,0,.03)],t)*np.maximum(0,smooth(21,9,w)-smooth(15,5,w))*smooth(6,15,D)*smooth(3,12,pad)
# ---- Gorge: twice as wide to take off from and to land on
open_=(1-smooth(0,.05,fan))*smooth(7,9.5,D)*(1-keep)
H=mix(H,orig(core.take)+.02*N,smooth(17,8.5,J)*smooth(-40,-31,x)*(x<=-6.5)*open_)
H=mix(H,orig(core.land)+.02*N,smooth(17,8.5,J)*smooth(9.5,13,x)*smooth(48,38,x)*open_*smooth(4,6,E))
# ---- The bridge is wider now, so its banks are too
for x0,x1 in ((-21,-13.2),(16.2,22)):
 w=np.hypot(np.maximum(0,np.maximum(x0-x,x-x1)),2.6*np.maximum(0,np.maximum(pp.DECK[0]-.4-y,y-pp.DECK[1]-.6)));w=np.where((x<x1)&(x>x0-9) if x0<0 else (x>x0)&(x<x1+9),w,99)
 H=np.where(w<8,mix(H,12+.0*x,smooth(8,.6,w)*(1-smooth(0,.05,fan))),H)
under=(y>pp.DECK[0])&(y<pp.DECK[1])&(((x>12.4)&(x<16.4))|((x>-13.4)&(x<-9.4)));H=np.where(under,np.maximum(H,11.5),H)   # no wedge to drive into below its ends
# ---- Road 1: one long dip instead of a crest just before the bridge
q=lines[0];s0=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))];lo,hi=pp.CREST;m=(s0>=lo-4)&(s0<=hi+4)
near=np.full_like(H,1e9);arc=near.copy()
sel=np.s_[np.searchsorted(gy,-45):np.searchsorted(gy,35),np.searchsorted(gx,10):np.searchsorted(gx,80)]
for (a,b,_),s1 in zip(q[m],s0[m]):
 d=np.hypot(x[sel]-a,y[sel]-b);k=d<near[sel];near[sel]=np.where(k,d,near[sel]);arc[sel]=np.where(k,s1,arc[sel])
zq=lambda s1:np.interp(s1,s0,q[:,2])
fair=_pchip([lo,lo+12,.5*(lo+hi)-2,hi-12,hi],[zq(lo),zq(lo+12)-.05,pp.CREST_Z,zq(hi-12)-.25,zq(hi)])
H=np.where(near<16,mix(H,fair(np.clip(arc,lo,hi))+.02*N,smooth(15,6.5,near)*smooth(lo-3,lo+5,arc)*smooth(hi+3,hi-5,arc)*smooth(.4,3,pad)*(1-smooth(0,.05,fan))),H)
# ---- Causeway under the race pier: sand up to the deck, nothing to drive under
H=np.maximum(H,2.98-.42*box(190,248,146-9.6,146+9.6)*(x>170)-(x<=170)*99)
# ---- The lighthouse hill stands further south, out of the line of the gorge jump. Where it was, a long slope falls away
# to the east: whoever jumps the gorge flat out lands on it and rolls down to the beach.
hx,hy=pp.LIGHT;fallaway=profile([(40,7.4,-.02),(50,7.0,-.09),(60,5.6,-.17),(74,3.2,-.16),(98,.4,-.08)],x)+.24*np.minimum(0,y+54)+.05*N
zone=smooth(40,46,x)*smooth(110,98,x)*smooth(-13,-35,y)*smooth(-104,-94,y)*(1-smooth(0,.05,fan));H=mix(H,np.maximum(fallaway,np.minimum(H,.3)),zone*(1-keep))
r=np.hypot(x-hx,y-hy);H=np.where((r<48)&(x>36),mix(H,smax(H,13.9-.56*np.maximum(0,r-9),1),(1-keep)*(1-smooth(0,.05,fan))),H)
# ---- Fair every slope that would stop a car, except the gorge
cap=tan(radians(29));free=(1-keep)*(1-gorge)*smooth(-.2,.4,H)
for _,a,b,dx,dy,l,h in stunts:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy);free=free*(1-smooth(9,7,w)*smooth(-5,-3,t)*smooth(5,3,t))
for a,b,dx,dy in crests:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy);free=free*(1-smooth(12,9,w)*smooth(-6,-3,t)*smooth(5,3,t))
for hx,hy,hz,_ in pp.houses:free=free*smooth(6.2,7.4,np.maximum(abs(x-hx),abs(y-hy)))
for _ in range(70):
 g0=np.hypot(*np.gradient(H,gy,gx));k=np.clip((_most(g0)-cap)*3,0,1)*free
 if k.max()<=0:break
 H=mix(H,(np.roll(H,1,0)+np.roll(H,-1,0)+np.roll(H,1,1)+np.roll(H,-1,1))*.25,k)
# ---- Banks onto the roofs: one long curve from the hill to the roof edge, without a dip in front of it
for x0,x1,y0,y1,side,z,far in pp.banks:
 ns=side in 'NS';run={'N':y-y1,'S':y0-y,'E':x-x1,'W':x0-x}[side];l0,l1=(x0,x1) if ns else (y0,y1);q=x if ns else y;lat=np.maximum(0,np.maximum(l0-q,q-l1));s=np.linspace(l0,l1,13)
 edge={'N':y1,'S':y0,'E':x1,'W':x0}[side];sign=1 if side in 'NE' else -1
 def line(d):return np.array([np.mean([height(*((k+e,edge+sign*d) if ns else (edge+sign*d,k+e))) for e in (-2,0,2)]) for k in s])
 h0=line(far);m0=np.clip((line(far+1.5)-line(far-1.5))/3,-.34,.34);inside=np.clip(q,l0,l1);h0,m0=np.interp(inside,s,h0),np.interp(inside,s,m0)
 top=z-.1;m1=-np.clip((top-h0)/far*.55,-.12,.2);t=np.clip(run/far,0,1)                                     # slopes are per metre away from the house
 curve_=top*(1+2*t)*(1-t)**2+m1*far*t*(1-t)**2+h0*t*t*(3-2*t)+m0*far*t*t*(t-1)
 on=(run>-1.6)&(run<far);H=np.where(on,mix(H,np.clip(H,curve_-.6*lat,curve_+.6*lat),1-smooth(8.5,6.5,D)*(D<20)-(1-smooth(8.5,6.5,D)*(D<20))*smooth(2.6,1.7,pad)),H)
H=mix(H,before,smooth(0,.3,fan)*(y>-55))                              # the ways up from under the bridge and the falls stay as they were
# ---- Ground under each kicker is faired to a plane
kick=[]
for a,b in pp.kickers:
 r=np.hypot(x-a,y-b);m=r<pp.KICK_R+1;P=np.c_[x[m]-a,y[m]-b,np.ones(m.sum())];c0=np.linalg.lstsq(P,H[m],rcond=None)[0]
 H=mix(H,c0[0]*(x-a)+c0[1]*(y-b)+c0[2],smooth(pp.KICK_R+(9 if at(pad,a,b)<26 else 15),pp.KICK_R+.5,r)*smooth(1.7,9,pad)*smooth(6.5,11,D));kick.append((a,b,float(c0[2]),float(c0[0]),float(c0[1])))
# ---- The sea. Ships first: shoal under each one, a bank to land on, and a wet way back.
ships=[];bank=np.full_like(H,-9.);bars=0*H;berth=0*H
for q,(sx,sy,ang),turn in zip(lines,moor,pp.SPIT):
 dx,dy=sin(ang),-cos(ang);a,b=q[0,:2];t=(x-a)*dx+(y-b)*dy;w=(y-b)*dx-(x-a)*dy;ships.append((sx,sy,ang,dx,dy))   # dx, dy points out to sea
 e=np.hypot((t-pp.BANK_AT)/pp.BANK_L,w/pp.BANK_W)*(1+.1*M+.05*S(3*np.arctan2(w,t-pp.BANK_AT)))
 bank=np.maximum(bank,np.where(e<1,.95*smooth(1,.25,e)-.02+.12*N*smooth(1,.6,e),-9))
 loop=abs(np.hypot((t-pp.BANK_AT*.42)/(pp.BANK_AT*.62),w/42)-1)*34                                      # horseshoe back to the beach
 bars=np.maximum(bars,smooth(11,4,loop)*(w*turn>0)*(t<pp.BANK_AT+8)*smooth(.3,-.05,H)*(t>2))
 berth=np.maximum(berth,smooth(19,12,abs(w))*smooth(-2,4,t)*smooth(46,36,t))
H=np.where(H<.3,np.maximum(bank,H),H)
wet=(H<0)&~((abs(x-1.4)<12)&(y>-74)&(y<14))
ux=np.arange(gx[0],gx[-1]+1);uy=np.arange(gy[0],gy[-1]+1)
_j,_i=np.interp(uy,gy,np.arange(len(gy))),np.interp(ux,gx,np.arange(len(gx)))
off=_far(_sample(H,*np.broadcast_arrays(_j[:,None],_i[None]))<0)
off=np.maximum(0,_sample(off,y-uy[0],x-ux[0])-.5)
wob=noise(x*.07+3,y*.07-1);fine=noise(x*.19,y*.17+5)
e=np.maximum(0,off*(1+.42*wob)+2.2*fine*smooth(3,12,off))
deep=np.interp(e,[0,3,9,17,24,34,52,85,130],[0,.16,.32,.55,1.15,2.3,4.1,6.2,8.])
deep-=smooth(.05,.5,noise(x*.055-7,y*.06+2))*1.7*np.exp(-((e-33)/7)**2)                              # sandbars offshore
deep+=smooth(.1,.55,noise(x*.09+11,y*.08))*.55*np.exp(-((e-13)/5)**2)                                 # dark gullies close in
deep=mix(deep,np.minimum(deep,.42+.08*wob),bars);deep=mix(deep,np.minimum(deep,.5),berth)
for label,a,b,dx,dy,l,h in stunts[:2]:                                                                 # wade back from the islands
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy);deep=mix(deep,np.minimum(deep,.38),smooth(16,9,w)*smooth(2,6,t)*smooth(l+16,l+8,t))
mouth=np.exp(-((x-1.4+5*S((y+70)*.07))/(6-.12*np.minimum(0,y+80)))**2)*smooth(-70,-90,y);deep=np.maximum(deep,mouth*(.25+2.4*smooth(-74,-112,y)))
border=np.minimum(np.minimum(x-gx[0],gx[-1]-x),np.minimum(y-gy[0],gy[-1]-y));deep=np.maximum(deep,8*smooth(36,4,border+6*wob))   # deep water all along the edge
H=np.where(wet,-np.maximum(deep,.0),H)
# ---- River and spring: riffles, and pools that are clearly deeper
for a,b,u,v,z in pp.pools:
 H=np.where(H<.4,np.minimum(H,mix(H,z+.05*Q,smooth(1.05,.45,np.hypot((x-a)/u,(y-b)/v)))),H)
a,b,u,v,z=pp.spring;H=mix(H,np.minimum(H,z+.03*Q),smooth(1,.45,np.hypot((x-a)/u,(y-b)/v)))
H=np.where(pad<=1.35,before,H)
H=np.where((D<5.5)&~((near<16)&(arc>lo-3)&(arc<hi+3))&(before>.2)&(x<186)&((abs(x-1.5)>19)|(abs(y+21)>9)),before,H)
# ---- Every bit of ground a car can reach is drivable. drivable_coast.py works out the change, because Blender has no fast Python
import os
RAW=H.copy();_f='source/drivable-coast.npz'
if os.path.exists(_f) and not os.environ.get('RAW_GROUND'):
 _z=np.load(_f);assert _z['d'].shape==H.shape and abs(H[::16,::16]-_z['was']).max()<.03,'The ground has changed: run python source/drivable_coast.py again';H=H+_z['d']/100.
grad=np.hypot(*np.gradient(H,gy,gx))
def floorz(a,b):return 12.05 if -13.5<a<16.5 and pp.DECK[0]<b<pp.DECK[1] else height(a,b)
old_lines=lines;lines=[np.c_[q[:,:2],[floorz(a,b) for a,b,_ in q]] for q in lines]
huts=[]                                                                                                # the scattered houses are gone
