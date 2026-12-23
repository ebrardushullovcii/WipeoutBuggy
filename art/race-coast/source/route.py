import numpy as np
from math import *
course=[(88,0),(48,-64),(55,128),(48,-64),(156,0),(71,119),(66,0),(57,-105),(60,0),(67,-113),(85,0),(60,79),(50,0),(48,-66),(54,132),(48,-66),(56,0),(62,124),(102,0),(57,-92),(105,0)]
# Coordinates in metres. Arc directions are positive counterclockwise.
def ease(a,b,x):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def window(a,b,x,f=8):return ease(a-f,a,x)*ease(b+f,b,x)
X0=Y0=A0=L=0
segs=[]
for r,d in course:
 length=abs(r*radians(d)) if d else r
 k=radians(d)/length
 segs.append((L,X0,Y0,A0,k))
 if d:
  X0+=(sin(A0+radians(d))-sin(A0))/k
  Y0+=(cos(A0)-cos(A0+radians(d)))/k
 else:X0+=r*cos(A0);Y0+=r*sin(A0)
 A0+=radians(d);L+=length
segs=np.array(segs)
def line(a):
 i=np.maximum(0,np.searchsorted(segs[:,0],a,side='right')-1)
 d,x,y,h,k=segs.T[:,i]
 u=a-d;t=h+k*u;den=np.where(k==0,1,k)
 return x+np.where(k==0,np.cos(h)*u,(np.sin(t)-np.sin(h))/den),y+np.where(k==0,np.sin(h)*u,(np.cos(h)-np.cos(t))/den),t
cuts=[(segs[i,0],segs[i+3,0]) for i in [1,13]]
# lip station, incoming floor, kick, receiving shelf, open gap
jumps=[(382,14,.34,10,18),(1012,22,.34,20,12),(1656,33,.32,29,16)]
# cubic Hermite elevation, with each launch modelled independently
keys=[(-48,6),(30,6),(61,8.5),(88,8.5),(126,8.5),(163,5),(210,9),(243,6.8),(280,8.5),(319,8.5),(362,14),(434,10),(495,6),(548,12),(578,10),(638,18),(680,16),(722,11),(775,18),(810,17),(860,21),(918,12),(960,19),(992,22),(1064,20),(1110,25),(1154,21.5),(1195,24),(1240,24),(1284,19),(1320,21),(1369,28),(1400,24),(1441,24),(1480,24),(1536,30),(1584,25),(1636,33),(1708,29),(1740,26),(1782,31),(1830,25),(1864,22),(1900,23),(2020,23)]
# Crests between the big jumps: station and height. High ones on the straights, where a flying car stays on the road,
# low rollers in the bends. Clear of the grid, forks, drop spans and landings.
crests=[(62,1.9),(180,.9),(235,.9),(456,1.),(520,.9),(570,.9),(648,1.9),(722,.9),(764,.9),(806,1.9),(892,.9),(942,.9),(1108,.9),(1167,1.9),(1290,.9),(1345,.9),(1530,.9),(1585,.9),(1772,.9),(1836,1.9),(1878,1.9)]
CREST_L=17.
def grade(a):
 a=np.asarray(a);d,h=np.array(keys).T
 i=np.clip(np.searchsorted(d,a)-1,0,len(d)-2)
 z=h[i]+(h[i+1]-h[i])*ease(d[i],d[i+1],a)
 for p,q in crests:z=z+q*np.clip(1-np.abs(a-p)/CREST_L,0,1)**1.35
 for p,g,m,shelf,gap in jumps:
  u=a-p
  z=np.where((u>=-20)&(u<=0),g+m/40*(20+u)**2,z)
  z=np.where((u>0)&(u<52),shelf+(.00215 if p==1012 else .0035)*np.maximum(52-u,0)**2,z)
 return z
def original_width(a):
 return 7.25+2.8*window(-80,34,a,35)+1.35*window(167,241,a,32)+2*window(395,480,a,32)+1.65*window(757,894,a,46)+1.98*window(1030,1100,a,28)+1.3*window(1261,1370,a,42)+2.8*window(1670,1740,a,27)+3.55*window(1860,2020,a,36)
def racing(a):
 a=np.asarray(a)
 # 20 m of racing sand opens on the inside of tight turns and at the timber.
 w=10+1.6*ease(.07,.36,abs(line(a+10)[2]-line(a-10)[2]))
 for p,*_ in jumps:w=np.maximum(w,10+5*window(p-20,p,a,24))
 return w
def width(a):
 # Only the recovery apron below each landing keeps the full runout.
 w=racing(a)
 for p,g,m,h,gap in jumps:
  w=np.maximum(w,10+24*window(p+gap+3,p+60,a,28)*ease(p,p+gap,a))
 return w
def shoulder(a):
 # Half-width. The two broad receiving fans also catch outward yaw at speed.
 a=np.asarray(a)
 w=15.+1.5*window(-50,41,a,20)+1.5*window(1870,2000,a,36)
 for a0,a1 in cuts:
  for p in (a0,a1):w=np.maximum(w,15+3.5*window(p-14,p+14,a,22))
 for p,g,m,h,gap in jumps:
  w=np.maximum(w,15+5*window(p-20,p+12,a,24))
  w=np.maximum(w,15+19*window(p+gap+3,p+60,a,24))
 return w
def shortcut_width(i,l):
 return (6.5 if i==0 else 6.)+5.5*ease(56,20,np.minimum(l,cutlen(i)-l))
def bank(a):
 b=(line(a+12)[2]-line(a-12)[2])*.235
 for entry,exit_ in cuts:
  b*=ease(26,49,abs(a-entry))*ease(26,49,abs(a-exit_))
 return b
def surface(a,u):
 # Preserve original grid and item heights. Roll the crown out to a nearly flat shoulder.
 v=np.minimum(np.abs(u),6.)
 crown=.095*(v/original_width(a))**2+.011*np.maximum(np.abs(u)-6,0)
 return grade(a)+u*bank(a)-crown
def ramp_z(i,a,u):
 p=jumps[i][0]
 return surface(a,u)-ease(20,27,np.abs(u))*.8*(np.clip((a-p+20)/20,0,1)**2)

def cross(a,u=0):
 x,y,t=line(a)
 return x+np.sin(t)*u,y-np.cos(t)*u,surface(a,u)
def short(i,l,u=0):
 a,b=cuts[i];x,y,t=line(a);xx,yy,_=line(b);d=hypot(xx-x,yy-y)
 return x+l*np.cos(t)+u*np.sin(t),y+l*np.sin(t)-u*np.cos(t),grade(a)+.018+(.7 if i==0 else 2.65)*np.sin(pi*l/d)**2*window(44,d-44,l,28)
def cutlen(i):
 a,b=cuts[i];return hypot(*(np.array(line(a))-np.array(line(b)))[:2])
if __name__=='__main__':
 from scipy.spatial import cKDTree
 from scipy.ndimage import gaussian_filter,zoom
 import os
 os.makedirs('work',exist_ok=True)
 aa=np.linspace(0,L,20000)
 xyz=np.array(cross(aa))
 for p,g,m,shelf,gap in jumps:
  mask=(aa>p)&(aa<p+gap)
  xyz[2,mask]=np.interp(aa[mask],[p,p+gap],[grade(p),grade(p+gap)])
 print('Finish',L,'road',np.linalg.norm(np.diff(xyz,axis=1),axis=0).sum())
 for i,(a,b) in enumerate(cuts):print('Cut',a,b,cutlen(i),b-a-cutlen(i))
 for p,g,m,shelf,gap in jumps:
  print('Launch',p)
  for speed in [16,18,20,22,24,26,28,30,32]:
   for u in [-5,0,5]:
    slope=(surface(p,u)-surface(p-2,u))*.5
    x=np.arange(.05,100,.05)
    z=surface(p,u)+slope*x-4.905*(1+slope*slope)*(x/speed)**2
    idx=np.where((x>=gap)&(z<=surface(p+x,u)))[0][0]
    print(speed,u,round(x[idx],2),'clear',round(z[int(gap*20)-1]-surface(p+gap,u),2),end=' | ')
   print()
 # Half-metre samples for the terrain fitting pass, smoothed away from the roads.
 a=np.arange(-36,L+60,.5)
 x,y,t=line(a)
 tree=cKDTree(np.c_[x,y])
 yy,xx=np.mgrid[-270:450:1.5,-174:1410:1.5]
 dist,ii=tree.query(np.stack([xx,yy],axis=-1))
 S=a[ii];U=(xx-x[ii])*np.sin(t[ii])-(yy-y[ii])*np.cos(t[ii])
 rng=np.random.default_rng(752)
 def noise(n):return zoom(rng.normal(0,.62,(n,2*n)),(yy.shape[0]/n,yy.shape[1]/(2*n)))
 M,N,Q,F=noise(15),noise(38),noise(97),noise(245)
 desert=ease(510,864,xx+.27*yy+19*M+12*N)
 # A tide-cut chain of meadows, connected to the mainland in the east
 w=shoulder(S);e=dist-w
 bound=68+8*M+6*N+2*Q+9*np.sin(S*.026)+6*np.sin(S*.052)+desert*44
 bound=np.maximum(bound,w+36)
 base=grade(S)
 z=base+4+M*9+4*N+1.8*Q+.38*F
 surf=surface(S,np.clip(U,-w-4,w+4))
 z=z*(1-ease(bound-17,bound+6,dist))-6*ease(bound-17,bound+6,dist)
 z=z*(1-desert)+desert*(12+M*7+4*N+Q*1.5+.3*F+7*ease(960,1120,xx))
 z=gaussian_filter(z,2.6)
 z+=Q+.29*F
 f=ease(4,31,e)
 z=surf*(1-f)+f*z+ease(4,17,e)*(.24*F+.62*N)
 # hollow out the inlets under the two bridges
 for i,(a0,a1) in enumerate(cuts):
  x0,y0,t0=line(a0);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
  amount=window(67,cutlen(i)-67,l,16)*ease(33,11,abs(u)+N*3)*ease(4,13,e)
  z+=amount*((-5 if not i else 5)+N*1.7+Q-z)
  # The access ramps displace the shoulder below the exposed planks.
  profile=short(i,l)[2]-.11
  z+=window(20,cutlen(i)-20,l,7)*ease(18,12,abs(u))*np.minimum(0,profile-z)
 # The central sand, the shortcut shoulders and the cut banks all meet the same grid.
 for i,(a0,a1) in enumerate(cuts):
  x0,y0,t0=line(a0)
  l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0)
  u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
  end=np.minimum(l,cutlen(i)-l)
  deck=short(i,l)[2]
  z+=ease(-6,10,end)*ease(22,13,abs(u))*ease(67,40,end)*(deck-.11-z)
  z+=ease(-1,4,end)*ease(19,13,abs(u))*np.minimum(0,deck-.15-z)
 # Widen the shoulders rather than leaving the old cliffs just below a bigger mesh.
 z+=ease(6,1,e)*np.minimum(0,surf-.18-z)
 for i,(p,g,m,h,gap) in enumerate(jumps):
  x0,y0,t0=line(p)
  l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0)
  u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
  # Shape adjoining ground to the bank right up to the top, on both sides.
  shoulder=ramp_z(i,np.minimum(p+l,p),u)-.082+np.maximum(l,0)*(m-.083*ease(20,27,abs(u)))
  z+=ease(-25,-18,l)*ease(4,2.05,l)*ease(37,28.5,abs(u))*(shoulder-z)
  # Let the sand fall away immediately beyond the timber. A continued grade
  # under a slow car would brush its rear tyres after the intended takeoff.
  z-=.37*ease(.04,1.85,l)*ease(5,3,l)*ease(32,27,abs(u))
  # Gap geometry ends below each lip, never pokes through a wheel contact.
  amount=ease(2.06,5.3,l)*ease(gap,gap-3.5,l)*ease(43,30,abs(u))
  z+=amount*((-6.5 if p==382 else h-10)+.47*Q-z)
  z-=.38*window(4,gap+4,l,1.5)*ease(39,33,abs(u))
  z+=ease(gap-2,gap+1,l)*ease(gap+12,gap+7,l)*ease(40,34,abs(u))*np.minimum(0,surface(p+np.maximum(l,gap),u)-.16-z)
 # Wide tide shelf from signed distance to the waterline. A continuous bottom
 # survives under transparent water instead of ending at the old -4.9 m cut.
 from scipy.ndimage import distance_transform_edt
 wet=z<0
 distance=distance_transform_edt(wet)*1.5
 shelf=-.055-.031*distance-.16*ease(3,11,distance)
 deep=-5.5-6.5*ease(24,115,distance)+1.14*M+.69*N+.22*Q
 floor=shelf+(deep-shelf)*ease(9,39,distance+1.8*N)
 z=np.where(wet,floor,z)
 # A plunge pool below Glass Falls is several metres deep even at its narrowest.
 x0,y0,t0=line(jumps[0][0])
 pool=window(5,13,xx-x0,4)*ease(37,26,abs(yy-y0))
 z=np.where(wet,z-pool*4.2,z)
 # Flat boathouse row on the outside of the grid. The bank rises to the roof
 # from beyond the normal race corridor. The two sides feather into the tide flats.
 pad=window(-37,17,xx,7)*ease(12,6,abs(yy+32))
 z+=(5.76-z)*pad
 step=ease(-43,-23,xx)*ease(-19,-23,xx)*ease(9,3.3,abs(yy+32))
 z+=4.78*step
 # tank pad
 tx,ty,_=cross(L+38,-3)
 z+=(22.92-z)*ease(36,20,np.hypot(xx-tx,yy-ty))
 np.savez('work/land.npz',x=xx,y=yy,z=z,S=S,D=dist,M=M,N=N,Q=Q,F=F,B=desert)
