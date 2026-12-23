"""Fit one driveable height field. No Blender plug-ins, anonymous random inputs or external textures."""
from design import *
from scipy.ndimage import map_coordinates, gaussian_filter
import json
Path('work').mkdir(exist_ok=True)
Y,X=np.mgrid[-198:225,-282:283].astype(float)
def ease(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rect(x,y,w,h):return np.maximum(abs(X-x)-w/2,abs(Y-y)-h/2)
def dist(q):
 return cKDTree(q).query(np.stack((X,Y),-1))[0]
def height(x,y):
 a,b=np.broadcast_arrays(x,y)
 return map_coordinates(Z,[b.ravel()+198,a.ravel()+282],order=1,mode='nearest').reshape(a.shape)
def nearline(p,q):return dist(np.linspace(p,q,401))
D=dist(np.vstack(paths))
R=dist(river)
K=dist(mine)
G=dist(curve([(63,-34),(89,-7),(120,12),(159,14),(224,14),(267,14)]))
cross=nearline((0,-64),(0,59))
F=np.minimum.reduce([D,R,K,G,cross])
# Rolling red hardpan rises into the flanks of six tables. Lower pockets are slow dunes.
Z=6+1.85*np.sin(X*.047+Y*.018)+1.75*np.sin(.041*Y-.012*X)+.65*np.sin(.075*Y+.061*X)
ripple=.58*np.cos(.19*X+.056*Y+.65*np.sin(.081*Y))
sand=np.ones_like(Z)
for x,y,w,h in [(-137,-148,81,36),(-149,-53,57,37),(-58,101,45,33),(69,-84,57,34),(147,-22,64,35),(152,101,57,32),(-214,151,43,48),(241,101,39,65),(-248,18,34,47),(0,202,67,32)]:
 sand=np.minimum(sand,np.hypot((X-x)/w,(Y-y)/h))
Z+=ease(1.42,.76,sand)*(2.22+ripple+.42*np.sin(.127*Y)-Z)
for x,y,r,h in mesas:
 d=np.hypot((X-x)*.93,(Y-y)*1.1)+1.5*np.sin(X*.12+Y*.11)
 Z+=ease(r+34,r,d)*(h-Z)
# The dry racing loop dives into a continuous banked bed. Road crossings stay flush.
Z+=ease(28,7,R)*(3.7+.75*np.sin(.047*X+.017*Y)-Z)
Z+=ease(24,5,D)*(np.maximum(4.1,gaussian_filter(Z,6))-Z)
Z+=ease(27,8,K)*(5.4-Z)
Z+=ease(19,7,G)*(5.-Z)
for a,b in (cannon,catch):
 Z+=ease(21,7,np.hypot(X-a,Y-b))*(float(height(a,b))-Z)
Z+=ease(44,21,np.hypot(X,Y))*(8.-Z)
Z+=ease(22,8,cross)*(8.-Z)
Z+=ease(17,1,rect(-22.5,-113,72,24))*(6.-Z)
# Hard run-ups to the mill and the two mesas. Only the south launch is for the long airborne prize.
for i,(x,y,h) in enumerate(lips):
 u=X-x;v=abs(Y-y)
 slope=[.265,.42,.27,.25][i]
 ascent=h-10*slope+.025*slope*np.maximum(u+20,0)**2
 top=np.where(u<=0,ascent,h)
 far=[11,17,32,32][i]
 k=ease(-47,-16,u)*ease(far,0,u)*ease(20,7,v)
 Z+=k*ease(4,10,D)*(top-Z)
# Level pads on a feathered patch. Freeze their centres before spreading the skirts.
levels=[]
for g in groups:
 levels.append(float(height(g.x,g.y)))
for i,(r,x,y,t,n) in enumerate(sites):
 if not n:levels.append(float(height(x,y)))
regions=[g.outside(X,Y) for g in groups]+[rect(x,y,8,8) for r,x,y,t,n in sites if not n]
for edge,level in zip(regions,levels):Z+=ease(14.,1.,edge)*(level-Z)
Z=gaussian_filter(Z,.75)
Z+=ease(13,3,D)*(gaussian_filter(Z,4)-Z)
for edge,level in zip(regions,levels):Z[edge<=1.45]=level
for i,edge in enumerate(regions):assert abs(Z[edge<=.75]-levels[i]).max()<.001
# Let the lee sides roll down at a climbable grade. Propagate the highest
# neighbouring sample in eight directions, respecting lower fixed pad heights.
from scipy.ndimage import grey_dilation
falloff=-.42*np.hypot(*np.mgrid[-1:2,-1:2])
def envelope(z):
 for k in range(42):
  changed=grey_dilation(z,structure=falloff)
  if np.max(changed-z)<.00001:break
  z=changed
 return z
pinned=np.minimum.reduce(regions)<=1.45
ceiling=-envelope(np.where(pinned,-Z,-999.))
Z=np.minimum(ceiling,envelope(Z))
assert max(abs(Z[e<.7]-h).max() for e,h in zip(regions,levels))<.001
# Smooth shape and route identity are all that a first drive needs.
C=np.zeros((*Z.shape,3))
def dye(c,w=1):
 a=np.array(list(bytes.fromhex(c)))/255.
 C[:]+=np.asarray(w)[...,None]*(a-C)
dye('e67944')
dye('ffad54',ease(3,13,Z)*.59)
dye('d35637',ease(.2,.47,np.hypot(*np.gradient(Z))))
dye('ffe393',ease(1.24,.81,sand)*ease(4.3,3.1,Z))
dye('c66944',ease(15,9,R))
dye('eb9955',ease(10,8,R))
dye('eeaa5e',ease(8,5.8,np.minimum.reduce([K,G,cross])))
dye('d95e34',ease(9,6,D))
dye('ffbd69',ease(7,5.4,D))
dye('ffdd8a',ease(1.8,.55,abs(D-5.8))*.69)
dye('f1ab60',ease(23,18,np.hypot(X,Y)))
dye('ffbd69',ease(9,5,cross))
# Keep the playable surface above the water classifier. Sand only counts up to Z 3.4.
Z=np.maximum(1.7,Z)
def xyz(q):
 q=np.asarray(q)
 return np.c_[q,height(*q.T)]
def length(q):return np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
plan=dict(barriers=barriers(),names=names,roads=[xyz(q).tolist() for q in paths],river=xyz(river).tolist(),mine=xyz(mine).tolist(),
 groups=[dict(vars(g),corners=g.corners(),h=levels[i]) for i,g in enumerate(groups)],sites=sites,town=town,spans=spans,
 gate=gate,cannon=cannon,catch=catch,lips=lips,mesas=mesas)
print('Road length / grade',[(round(float(length(q)),1),round(float(np.max(abs(np.diff(np.array(q)[:,2]))/np.linalg.norm(np.diff(np.array(q)[:,:2],axis=0),axis=1))),3)) for q in plan['roads']])
print('loop',length(xyz(river)), 'min,max',Z.min(),Z.max())
if __name__=='__main__':
 np.savez('work/map.npz',z=Z.astype('f'),rgb=C.astype('f'))
def launch(a,b):
 # Take the slope under the front and rear axles at the crest.
 return (float(height(a,b))-float(height(a-2.8,b)))/2.8
def flight(a,b,v,l):
 m=launch(a,b)
 return float(height(a,b))+l*m-4.905*(1+m*m)*(l/(v/3.6))**2
def groundloot(label,a,b):return (label,a,b,float(height(a,b))+.82)
loot=[groundloot('Copper table',-117,10),groundloot('Kiln table',111,54),
 ('Mill roof',-46,-113,14.02),('Pay office',4,-113,10.92),
 groundloot('Mine floor',-132,67),groundloot('Red bend',-10,156),
 groundloot('Lee dune',-155,-148),groundloot('Sail rock',150,164),
 groundloot('Cannon landing',*catch),groundloot('North rim',-62,176),
 groundloot('West wind',-233,-32),('Long jump',-12,-181,flight(-43,-181,95,31)+.82)]
if __name__=='__main__':
 plan.update(resets=resets,loot=loot)
 Path('work/map.json').write_text(json.dumps(plan))
