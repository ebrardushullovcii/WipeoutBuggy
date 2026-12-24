"""Does the ground, a rock or a building stick into the road, the shortcuts or the space above them? python source/clearance.py
Needs work/land.npz (source/land.py) and work/collision-game.npz (source/verify.py with the game's race export)."""
import sys;sys.path[:0]=['source']
from route import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
q=np.load('work/land.npz');z,x0,y0,ST=q['z'],q['x'][0,0],q['y'][0,0],q['x'][0,1]-q['x'][0,0]
ground=lambda x,y:map_coordinates(z,[(y-y0)/ST,(x-x0)/ST],order=1)
a=np.arange(-50,L+18,.25)
for p,g,m,h,gap in jumps:a=a[(a<=p-20)|(a>=p+gap)]
bad=0
for v in np.linspace(-1,1,21):
 x,y,h=cross(a,v*width(a));d=ground(x,y)-h;k=int(d.argmax());bad+=d[k]>.02
 if d[k]>-.05:print('road, %+.1f of its width: ground at most %+.2f m, station %.0f'%(v,d[k],a[k]))
for i in (0,1):
 l=np.arange(0,cutlen(i),.25)
 for v in np.linspace(-1,1,21):
  x,y,h=short(i,l,v*shortcut_width(i,l));d=ground(x,y)-h;k=int(d.argmax());bad+=d[k]>.02
  if d[k]>-.03:print(cut_names[i],'%+.1f: ground at most %+.2f m, at %.0f m'%(v,d[k],l[k]))
# Solid shapes in the space a car needs: 0.35 to 3.5 m above the road, a metre inside the kerb
w=np.load('work/collision-game.npz');names=w['names'];road=np.array([n.startswith(('Track_solid','Ship_deck')) for n in names]);k=~road[w['id']];T=w['tri'][k];rng=np.random.default_rng(1);r=np.sqrt(rng.random((len(T),16)));s=rng.random((len(T),16))
pts=((1-r)[...,None]*T[:,None,0]+(r*(1-s))[...,None]*T[:,None,1]+(r*s)[...,None]*T[:,None,2]).reshape(-1,3);who=np.repeat(w['id'][k],16)
# (the floating roofs are left out: they're low ramps and stand in the road on purpose)
def check(tag,x,y,t,wide,height):
 global bad
 d,j=cKDTree(np.c_[x,y]).query(pts[:,:2],distance_upper_bound=20,workers=4);ok=np.isfinite(d);p,o,j=pts[ok],who[ok],j[ok];u=(p[:,0]-x[j])*np.sin(t[j])-(p[:,1]-y[j])*np.cos(t[j]);h=height(j,np.clip(u,-wide[j],wide[j]))
 hit=(abs(u)<wide[j]-1)&(p[:,2]>h+.35)&(p[:,2]<h+3.5);found={str(names[n]):(int(j[hit&(o==n)].min()),int(j[hit&(o==n)].max())) for n in set(o[hit]) if names[n]!='Floating_roof'};bad+=len(found);print(tag,'solids in the way:',found or 'none')
for tag,p0,p1 in (('road before the drain,',-40,1150),('road after it,',1150,int(L+38))):l=np.arange(p0,p1,.4);x,y,t=line(l);check(tag,x,y,t,racing(l),lambda j,u:surface(l[j],u))
for i in (0,1):l=np.arange(0,cutlen(i),.4);x,y,_=short(i,l);check(cut_names[i],x,y,np.full(len(l),float(line(cuts[i][0])[2])),shortcut_width(i,l)+0*l,lambda j,u:deck(i,l[j],u))
print('FAILED' if bad else 'clear')
