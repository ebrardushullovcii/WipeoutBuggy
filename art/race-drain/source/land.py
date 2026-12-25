"""The ground from the dam to the sea as one height field. The start lies in the dam's own valley. Nothing near the road is steeper than a car climbs.
python source/land.py writes work/land.npz (needs work/damground.npz from source/neighbour.py)."""
import sys;sys.path.insert(0,'source')
from route import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,zoom,map_coordinates,grey_erosion
STEP=2.;X0_,X1_,Y0_,Y1_=-120.,1720.,-230.,420.
SEABED=-7.;BED=(7.,14.,0,0)                                            # how deep the first two gaps are; the last two are the sea
STREAM=(-35.,7.,4.4,2.7)                                               # beside the start: middle, half width, depth of its bed and of its water below the road
def stream_on(a):return ease(-70,-50,a)*ease(J[0]+6,J[0]-6,a)
def funnel(r,edge):
 """The drain inside the loop: a basin that gets a little steeper towards the hole."""
 k=np.clip(DRAIN[2]-15.5-r,0,None);return edge-.16*k-.0078*np.minimum(k,34)**2
def rim(x,y):
 """Height of the drain's edge all the way round. In the quarter where the road isn't, it climbs from the way out to the way in."""
 a=np.linspace(at(11),at(12),200);X,Y,_=line(a);t=np.unwrap(np.arctan2(Y-DRAIN[1],X-DRAIN[0]));g=surface(a,-15.5)
 k=np.linspace(0,1,30)[1:];q=np.interp((np.arctan2(y-DRAIN[1],x-DRAIN[0])-t[0])%(2*pi),np.r_[t-t[0],t[-1]-t[0]+k*(2*pi-t[-1]+t[0])],np.r_[g,g[-1]+ease(0,1,k)*(g[0]-g[-1])])
 return g.mean()+(q-g.mean())*ease(4,40,np.hypot(x-DRAIN[0],y-DRAIN[1]))
def build():
 yy,xx=np.mgrid[Y0_:Y1_+.1:STEP,X0_:X1_+.1:STEP];pts=np.stack([xx,yy],-1)
 a=np.arange(-60,L+60,.5);free=abs(a-over)>ARCH-2;a=a[free];x,y,t=line(a);dist,ii=cKDTree(np.c_[x,y]).query(pts,workers=4)
 S=a[ii];U=(xx-x[ii])*np.sin(t[ii])-(yy-y[ii])*np.cos(t[ii])
 rng=np.random.default_rng(2312)
 def noise(n):return zoom(rng.normal(0,.62,(n,3*n)),(yy.shape[0]/n,yy.shape[1]/(3*n)))[:yy.shape[0],:yy.shape[1]]
 M,N,Q=noise(7),noise(18),noise(60)
 w=shoulder(S);e=dist-w
 x0,y0,t0=line(over);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0);on=(abs(S-over)<ARCH+30)&(abs(l)<ARCH-2)      # the banks end at the aqueduct, without a round cap
 e=np.where(on,np.hypot(ARCH-2-abs(l),np.maximum(abs(u)-w,0)),e);dist=np.where(on,np.maximum(dist,w+e),dist)
 # ---- Hills beside the road, by station. After jump 3 the land ends and the harbour begins
 W=np.interp(S,[-60,60,200,300,400,520,640,740,800,900,1000,1290,1350,1420,1480],[3,4,7,9,8,10,8,12,13,9,7,7,9,8,3]);W=gaussian_filter(W,5);base=gaussian_filter(np.interp(S,a,grade(a)),7)
 z=base+1.5+W*np.clip(.75+.5*M+.2*N,.15,1.7)*ease(0,26,e)+ease(30,140,e)*(6*M+3*N)+.5*Q
 z+=ease(16,75,e)*(gaussian_filter(z,13,mode='nearest')+2.5*N+.4*Q-z)     # far from the road the ground no longer follows its heights
 # ---- The sea: everything past the harbour's edge
 bay=np.clip(xx-(1085+30*M+18*N+.25*(yy-150)),-400,400);shore=ease(-60,130,bay)      # 0 on land, 1 at sea
 z=z*(1-shore)+shore*(SEABED+1.2*N)
 # ---- Limit every slope: steep hills get cut back, the road stays
 gap=np.zeros(z.shape,bool)
 for p,g,m,h_,G in jumps:x0,y0,t0=line(p);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0);gap|=(l>-3)&(l<G+3)&(abs(u)<(56 if p<J[2] else 74 if p<J[3] else 140))
 surf=surface(S,np.clip(U,-w-4,w+4))
 def soften(z,keep,k=.6,rounds=60):
  q=np.hypot(*np.mgrid[-1:2,-1:2])*STEP*k;src=np.where(gap,9e3,z)
  for _ in range(rounds):
   c=np.minimum(src,grey_erosion(src,structure=-q))
   if np.abs(c-src).max()<1e-3:break
   src=np.where(keep,src,c)
  return np.where(gap|keep,z,np.minimum(z,src))
 # ---- The dam's own ground at the start
 n=np.load('work/damground.npz');dx,dy=to_dam(xx,yy);dam=map_coordinates(n['Z'].astype(float),[dy-n['Y'][0],dx-n['X'][0]],order=1,mode='nearest')+DAM_Z;wd=ease(12,-46,xx+6*N);z+=wd*(dam-z)
 # ---- The road and its shoulders. In the harbour the quay falls off into the water at 30 degrees
 f=ease(1.5,24,e);z=surf-.16+f*(z-surf+.16)
 quay=(S>J[2]+8)&(S<J[3]+4);z=np.where(quay,np.maximum(np.minimum(z,surf-.16),np.maximum(SEABED,surf-.16-.58*np.maximum(e-1.5,0))),z)
 z=np.where((S>J[3]+4),SEABED+.6*N,z)                                 # below the ship there's only water
 z=np.where(e<=1.5,np.minimum(z,surf-.16),z)
 r=np.hypot(xx-DRAIN[0],yy-DRAIN[1]);inside=r<DRAIN[2]-15.;z=np.where(inside,funnel(r,rim(xx,yy)),z)      # the drain inside the loop
 z=soften(z,(e<=2)|(dist<w+1)|inside)
 # ---- The stream beside the start
 c,half,deep,_=STREAM;on=stream_on(S);z+=on*np.minimum(0,np.interp(S,a,grade(a))-deep+.55*np.maximum(abs(U-c)-half,0)-z)*(e>.5)
 # ---- Under the shortcuts
 for i in (0,1):
  a0=cuts[i][0];x0,y0,t0=line(a0);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0);d=cutlen(i);end=np.minimum(l,d-l);half=shortcut_width(i,np.clip(l,0,d));top=deck(i,np.clip(l,0,d),np.clip(u,-half,half),0.)   # across too: at the forks a shortcut leans
  on=(l>-1)&(l<d+1);low=float(grade(cuts[i][0]+130))-1.2 if i==0 else SEABED+1
  z+=window(56,d-56,l,16)*ease(half+22,half+4,abs(u))*(e>1)*ease(1,9,e)*np.minimum(0,low-z)
  z+=ease(-6,10,end)*ease(half+9,half+1,abs(u))*ease(50,34,end)*(top-.16-z)
  z+=on*ease(-1,4,end)*ease(half+6,half+2.5,abs(u))*np.minimum(0,top-.18-z)
 z+=ease(4,2,e)*(xx>-40)*(~inside)*np.minimum(0,np.where(S>J[3]+4,z,surf-.18)-z)      # the mouths of the shortcuts never lift the main road
 # ---- The gaps
 for i,((p,g,m,h_,G),(d0,s1,u1,run)) in enumerate(zip(jumps,fall)):
  x0,y0,t0=line(p);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0);here=abs(S-p)<130
  under_=ramp_z(i,np.minimum(p+l,p),u)-.14
  z+=here*ease(-25,-18,l)*ease(3.4,1.4,l)*ease(38,29,abs(u))*np.where(i<3,1,(l<2))*(under_-z)
  z+=here*(l>-22)*(l<.6)*(abs(u)<29)*np.minimum(0,under_-z)
  bed=float(grade(p+G))-BED[i] if i<2 else SEABED;reach=(46.,46.,60.,150.)[i];c=l-G/2;half=G/2-1.4+ease(40,80,abs(u))*3*(i>1)
  cut=ease(half+.4,half-2.8,abs(c))*ease(reach,reach-24,abs(u)+4*N)*here;z+=cut*(np.minimum(bed+.4*Q*(i<2),z)-z)
  if i<3:z+=here*ease(G-2.4,G-.4,l)*ease(G+12,G+7,l)*ease(40,34,abs(u))*np.minimum(0,surface(p+np.maximum(l,G),u)-.18-z)
 # ---- Below the aqueduct there is air
 x0,y0,t0=line(over);l=(xx-x0)*cos(t0)+(yy-y0)*sin(t0);u=(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
 z+=(abs(l)<ARCH+1)*ease(15,12.5,abs(u))*np.minimum(0,surface(over+l,np.clip(u,-12,12))-.25-3.*ease(ARCH-2,ARCH-14,abs(l))-z)
 # ---- Paint: meadows that turn into sand, gray rock where it's steep, wet and dark by the water
 C=np.zeros((*z.shape,3));col=lambda c:np.array(list(bytes.fromhex(c)))/255.
 def dye(c,k=1.):C[:]+=np.clip(np.broadcast_to(np.asarray(k,float),z.shape),0,1)[...,None]*(col(c)-C)
 gy,gx=np.gradient(z,STEP);slope=np.hypot(gx,gy);dye('9aa58c');dye('b3b79a',ease(-.1,.6,N+.4*Q));dye('c9bfa6',ease(960,1100,xx+20*N));dye('8d9096',ease(.45,.7,slope));dye('6f7f86',ease(1.4,-.4,z)*(xx>900))
 dye('8b7f70',ease(3.4,.2,e+.4*Q)*(e>-2)*.6);dye('7d8a90',1.*inside)
 return dict(x=xx,y=yy,z=z,S=S,D=dist,E=e,rgb=np.clip(C,0,1),slope=slope)
if __name__=='__main__':
 q=build();np.savez('work/land.npz',**{k:v.astype('f4') for k,v in q.items()});z=q['z'];print('grid',z.shape,'heights',round(float(z.min()),1),round(float(z.max()),1))
 near=(q['E']<40)&(q['E']>1);gapped=np.zeros(z.shape,bool)
 for p,*_,G in jumps:gapped|=abs(q['S']-p-G/2)<G/2+8
 s=np.degrees(np.arctan(q['slope']));k=near&~gapped;print('beside the road, not at the gaps: steeper than 36 degrees %.2f%%, than 45 %.2f%%'%(100*(s[k]>36).mean(),100*(s[k]>45).mean()));j=np.argwhere(k&(s>45))
 if len(j):print('steep near stations',sorted({int(q['S'][a,b]//20*20) for a,b in j}))
 from PIL import Image
 gy,gx=np.gradient(z,STEP);nz=1/np.sqrt(1+gx**2+gy**2);sh=np.clip((gx*.55-gy*.5+.67)*nz,0,1)*.85+.35;im=np.clip(q['rgb']*sh[...,None],0,1);im[z<0]=im[z<0]*.4+np.array([.15,.45,.6])*.6
 im[(q['D']<width(q['S']))]*=np.array([1.,.93,.8]);Image.fromarray((im[::-1]*255).astype('u1')).resize((1840,650)).save('work/land.png')
