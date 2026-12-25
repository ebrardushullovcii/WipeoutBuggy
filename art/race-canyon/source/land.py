"""The ground between Redwater and the dam as one height field. Both ends run into the neighbours' own ground.
python source/land.py writes work/land.npz (needs work/neighbours.npz)."""
import sys;sys.path.insert(0,'source')
from route import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
STEP=1.5;X0_,X1_,Y0_,Y1_=-171.,1629.,-570.,210.
def build():
 yy,xx=np.mgrid[Y0_:Y1_+.1:STEP,X0_:X1_+.1:STEP];pts=np.stack([xx,yy],-1)
 a=np.arange(-60,L+60,.5);free=abs(a-over)>44.;a=a[free];x,y,t=line(a);dist,ii=cKDTree(np.c_[x,y]).query(pts,workers=4)
 S=a[ii];U=(xx-x[ii])*np.sin(t[ii])-(yy-y[ii])*np.cos(t[ii])
 rng=np.random.default_rng(1911)
 def noise(n):return zoom(rng.normal(0,.62,(n,int(2.3*n))),(yy.shape[0]/n,yy.shape[1]/int(2.3*n)))[:yy.shape[0],:yy.shape[1]]
 M,N,Q,F=noise(12),noise(28),noise(80),noise(220)
 w=shoulder(S);e=dist-w
 B=1-gaussian_filter(ease(1500,1800,S),14)                              # 1 is red desert, 0 is the mountains
 # How high the walls stand beside the road, by station
 W=np.interp(S,[-60,60,90,330,400,520,575,720,775,840,930,1000,1200,1290,1420,1500,1640,1730,1830,1900,1990,2060,2180,2250],[5,4,2.5,2.5,7,13,24,20,9,13,16,17,13,13,20,17,17,11,14,16,8,2,5,3])
 W=gaussian_filter(W,7);base=gaussian_filter(grade(S),9)
 h=base+2.5+W*np.clip(.62+.5*M+.22*N,.12,1.6)+ease(30,150,e)*(5*M+3*N)
 k=h/6.5;step=6.5*(np.floor(k)+ease(.35,1.,k-np.floor(k)))+.7*Q+.25*F     # red rock in steps, meadows in soft hills
 z=B*step+(1-B)*(h+1.1*Q+.2*F)
 z=gaussian_filter(z,1.1)
 # ---- Both neighbours
 n=np.load('work/neighbours.npz')
 def sample(k,off):return map_coordinates(n[k+'_z'].astype(float),[yy-off[1]-n[k+'_y'][0],xx-off[0]-n[k+'_x'][0]],order=1,mode='nearest')+off[2]
 red,dam=sample('red',RED),sample('dam',DAM);wr=ease(26,-48,xx+10*N);wd=ease(1352,1440,xx)
 z+=wr*(red-z);z+=wd*(dam-z)
 r=np.hypot((xx-1392)*.9,yy+128);hill=70-.62*np.maximum(0,r-24+5*N)+3*M;z=np.where(xx<1445,np.maximum(z,hill),np.maximum(z,hill*ease(1470,1440,xx)+z*ease(1440,1470,xx)))      # the dam ends in a mountain
 # ---- The road and its shoulders
 surf=surface(S,np.clip(U,-w-4,w+4));f=ease(3,26,e);inner=ease(1452,1476,xx)*ease(9,14,dist)      # past the finish the dam's own ground takes over
 inner=np.maximum(inner,ease(-60,-74,xx))
 f=np.maximum(f,inner);z=surf*(1-f)+f*z
 z+=ease(6,1,e)*(1-inner)*np.minimum(0,surf-.18-z)
 z+=ease(13,10,dist)*(xx>-62)*(xx<1503)*np.minimum(0,surf-.18-z)
 # ---- Under the shortcuts
 for i in (0,1):
  a0=cuts[i][0];x0,y0,t0=line(a0);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0);d=cutlen(i);end=np.minimum(l,d-l);half=shortcut_width(i,np.clip(l,0,d));top=deck(i,np.clip(l,0,d),np.clip(u,-half,half),0.)   # the floor's height right here: at a fork it leans with the road
  on=(l>-1)&(l<d+1)
  if i==0:                                                              # level streets round the houses
   z+=window(48,d-48,l,14)*ease(24,15,abs(u))*(12.2-z)
   end=np.where(l<cut_lip[0],l,99.)                                      # no ramp down: the last roof ends in a jump, and level sand catches the cars
   z+=ease(cut_lip[0]-1,cut_lip[0]+5,l)*ease(d+12,d-4,l)*ease(24,14,abs(u))*ease(3,-1,e)*(S>cuts[0][1]-52)*(landing(l,u)-.12-z)
  else:                                                                 # a cutting through the hill
   z+=window(30,d-30,l,14)*ease(17,9,abs(u))*np.minimum(0,top-3.2-z)
  z+=ease(-6,10,end)*ease(half+9,half+1,abs(u))*ease(58,42,end)*(top-.11-z)
  z+=on*ease(-1,4,end)*ease(half+5,half+1.5,abs(u))*np.minimum(0,top-.15-z)
 # The mouths of the shortcuts never lift the sand of the main road
 z+=ease(4,1.5,e)*(1-inner)*np.minimum(0,surf-.18-z)
 # ---- The four jumps
 for i,((p,g,m,h_,gap),(d0,s1,u1,run)) in enumerate(zip(jumps,fall)):
  x0,y0,t0=line(p);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
  shoulder_=ramp_z(i,np.minimum(p+l,p),u)-.082+np.maximum(l,0)*(m-.083*ease(20,27,abs(u)))
  z+=ease(-25,-18,l)*ease(4,2.05,l)*ease(37,28.5,abs(u))*(shoulder_-z)
  z-=.37*ease(.04,1.85,l)*ease(5,3,l)*ease(32,27,abs(u))
  bed=float(grade(p+gap))-(8.,14.5,9.,13.6)[i];reach=(95.,62.,80.,120.)[i]      # each gap is a river bed that runs on to both sides
  c=l-gap/2-(0 if i==1 else 7*np.sin(u*.03))*ease(45,80,abs(u));half=gap/2-2.+ease(45,90,abs(u))*4
  cut=ease(half+.05,half-3.3,abs(c))*ease(reach,reach-22,abs(u)+4*N)*ease(4,12,np.where((S>p-60)&(S<p+run),99,e))
  z+=cut*(np.minimum(bed+.5*Q,z)-z)
  z+=ease(gap-2,gap+1,l)*ease(gap+12,gap+7,l)*ease(40,34,abs(u))*np.minimum(0,surface(p+np.maximum(l,gap),u)-.16-z)
 # ---- Below the rock bridge there is air
 x0,y0,t0=line(over);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
 z+=(abs(l)<ARCH+1)*ease(15,12.5,abs(u))*np.minimum(0,surface(over+l,np.clip(u,-12,12))-.2-3.*ease(ARCH-2,ARCH-14,abs(l))-z)
 # ---- Paint
 C=np.zeros((*z.shape,3));col=lambda c:np.array(list(bytes.fromhex(c)))/255.
 def dye(c,k=1.):C[:]+=np.clip(np.broadcast_to(np.asarray(k,float),z.shape),0,1)[...,None]*(col(c)-C)
 gy,gx=np.gradient(z,STEP);slope=np.hypot(gx,gy);v=z+1.6*N+.5*Q
 dye('e8914f');dye('f6bd77',ease(.35,.05,slope)*ease(-.6,.5,N+.5*Q));band=(v/6.5)%1;fine=ease(1.6,.9,slope)          # where a cliff is steeper than its stripes are wide, it stays one colour
 rock=ease(.42,.8,slope);dye('d2603a',rock);dye('a8402c',rock*fine*ease(.12,.3,band)*ease(.62,.42,band));dye('f0a468',rock*fine*ease(.72,.8,band)*ease(1.,.93,band));dye('7d3040',rock*fine*ease(.03,.06,band)*ease(.15,.11,band))
 g=1-B;meadow=g*ease(.95,.55,slope);dye('d8ac3c',g);dye('4f9b56',meadow*ease(-.15,.5,M+.7*N));dye('b9622f',meadow*ease(.45,.95,Q+.4*F)*.8);dye('8d93a0',g*ease(.7,1.05,slope))
 dye('a65a36',B*.7*ease(3.2,.2,e+.4*F+.5*Q)*ease(-3,-1,e));dye('9c6a35',g*.6*ease(3.2,.2,e+.4*F+.5*Q)*ease(-3,-1,e))
 for i,(p,_,_,_,gap) in enumerate(jumps):                               # pale river beds
  x0,y0,t0=line(p);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0);dye('ffe3b0' if i<2 else '6f8f96',(abs(l-gap/2)<gap/2+14)*(abs(u)<125)*ease(3.5,1.5,z-(float(grade(p+gap))-(8.,14.5,9.,13.6)[i])))
 def colour(k,off):
  c=n[k+'_c'].astype(float);c=np.stack([map_coordinates(c[...,j],[yy-off[1]-n[k+'_y'][0],xx-off[0]-n[k+'_x'][0]],order=1,mode='nearest') for j in range(3)],-1);return np.clip(c,0,1)**(1/2.2)
 for k,off,wt in (('red',RED,wr),('dam',DAM,wd)):
  c=colour(k,off)
  if k=='dam':c=autumn(c)
  wt=wt*ease(-1,5,e+99*(xx>1470))*np.where((k=='dam')&(xx<1437),ease(1395,1437,xx),1)*np.where((k=='dam')&(hill>dam+.5)&(xx<1470),0,1);C+=wt[...,None]*(c-C)
 return dict(x=xx,y=yy,z=z,S=S,D=dist,E=e,B=B,rgb=np.clip(C,0,1),slope=slope)
def autumn(c):
 """The dam's layout is still green. Here its meadows get the golden autumn of its finished corner."""
 green=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2]))*6,0,1)*.62;lum=c.mean(-1,keepdims=True);pale=np.clip((c.min(-1)-.62)*5,0,1)[...,None];return (c+green[...,None]*(np.array([1.38,1.08,.42])*lum-c))*(1-pale*np.array([.13,.16,.2]))
if __name__=='__main__':
 q=build();np.savez('work/land.npz',**{k:v.astype('f4') for k,v in q.items()});z=q['z'];print('grid',z.shape,'heights',round(float(z.min()),1),round(float(z.max()),1))
 from PIL import Image
 gy,gx=np.gradient(z,STEP);nz=1/np.sqrt(1+gx**2+gy**2);sh=np.clip((-gx*-.55-gy*.5+.67)*nz,0,1)*.85+.35;im=np.clip(q['rgb']*sh[...,None],0,1)
 xx,yy=q['x'],q['y'];dist=q['D'];im[dist<width(q['S'])]*=np.array([1.,.93,.8]);Image.fromarray((im[::-1]*255).astype('u1')).save('work/land.png')
