"""The ground as one height field: soft grass hills that never stand like a wall beside the road.
python source/land.py writes work/land.npz"""
import sys;sys.path.insert(0,'source')
from route import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,zoom
STEP=1.5;X0_,X1_,Y0_,Y1_=-171.,2229.,-309.,291.
BED=(8.,12.,8.,12.);REACH=(80.,80.,90.,110.)                           # how deep each gap is and how far it runs on to both sides
def frame(p,xx,yy):
 x0,y0,t0=line(p);return (xx-x0)*cos(t0)+(yy-y0)*sin(t0),(xx-x0)*sin(t0)-(yy-y0)*cos(t0)
def build():
 yy,xx=np.mgrid[Y0_:Y1_+.1:STEP,X0_:X1_+.1:STEP];pts=np.stack([xx,yy],-1)
 a=np.arange(-60,L+90,.5);x,y,t=line(a);dist,ii=cKDTree(np.c_[x,y]).query(pts,workers=4)
 S=a[ii];U=(xx-x[ii])*np.sin(t[ii])-(yy-y[ii])*np.cos(t[ii])
 rng=np.random.default_rng(909)
 def noise(n):return zoom(rng.normal(0,.62,(n,int(3.2*n))),(yy.shape[0]/n,yy.shape[1]/int(3.2*n)))[:yy.shape[0],:yy.shape[1]]
 M,N,Q=noise(7),noise(16),noise(60)
 w=shoulder(S);e=dist-w
 # The land takes its height from all of the road around it, near parts most, so there is no cliff between two stretches
 b=np.arange(-60,L+90,6.);bx,by,_=line(b);c=8;W=1/(np.hypot(xx[::c,::c,None]-bx,yy[::c,::c,None]-by)+6)**3.2;g=gaussian_filter(grade(b),1.5)
 base=(W*g).sum(-1)/W.sum(-1);base=gaussian_filter(zoom(base,(yy.shape[0]/base.shape[0],yy.shape[1]/base.shape[1]),order=1,grid_mode=True,mode='nearest'),6)
 h=base+1.5+3.2*M+1.6*N+ease(20,120,e)*(4*M+3*N)+.12*Q
 surf=surface(S,np.clip(U,-w-4,w+4));f=ease(3,34,e);z=surf*(1-f)+f*h
 z+=ease(6,1,e)*np.minimum(0,surf-.18-z)
 # ---- Under the shortcuts
 for i in (0,1):
  l,u=frame(cuts[i][0],xx,yy);d=cutlen(i);end=np.minimum(l,d-l);half=shortcut_width(i,np.clip(l,0,d));top=deck(i,np.clip(l,0,d),np.clip(u,-half,half),0.);on=(l>-1)&(l<d+1)   # across too: at the forks a shortcut leans
  z+=window(30,d-30,l,14)*ease(20,9,abs(u))*np.minimum(0,top-2.2-z)
  z+=ease(-6,10,end)*ease(half+9,half+1,abs(u))*ease(58,42,end)*(top-.11-z)
  z+=on*ease(-1,4,end)*ease(half+5,half+1.5,abs(u))*np.minimum(0,top-.15-z)
 z+=ease(4,1.5,e)*np.minimum(0,surf-.18-z)                              # the mouths of the shortcuts never lift the road's own edge
 # ---- The four gaps: ditches that run on to both sides and open up there
 for i,((p,g_,m,h_,gap),(d0,s1,u1,run)) in enumerate(zip(jumps,fall)):
  l,u=frame(p,xx,yy)
  lip=ramp_z(i,np.minimum(p+l,p),u)-.082+np.maximum(l,0)*(m-.083*ease(20,27,abs(u)))
  z+=ease(-25,-18,l)*ease(4,2.05,l)*ease(37,28.5,abs(u))*(lip-z)
  z-=.37*ease(.04,1.85,l)*ease(5,3,l)*ease(32,27,abs(u))
  bed=float(grade(p+gap))-BED[i];c_=l-gap/2;half=gap/2-2.+ease(40,75,abs(u))*4;soft=3.3+16*ease(36,60,abs(u))
  cut=np.clip((half-abs(c_)+.05*0+soft*ease(36,60,abs(u))*.6)/soft,0,1);cut=cut*cut*(3-2*cut)*ease(REACH[i],REACH[i]-46,abs(u))*ease(4,16,np.where((S>p-60)&(S<p+run),99,e))
  z+=cut*(np.minimum(bed+.1*Q,z)-z)
  z+=ease(gap-2,gap+1,l)*ease(gap+12,gap+7,l)*ease(40,34,abs(u))*np.minimum(0,surface(p+np.maximum(l,gap),u)-.16-z)
 # ---- Where two stretches of the road pull at the same ground, a step could be left. Smooth it away
 gap_=np.zeros(z.shape,bool)
 for i,(p,*_,g_) in enumerate(jumps):l,u=frame(p,xx,yy);gap_|=(l>-26)&(l<g_+14)&(abs(u)<REACH[i]+4)
 on_cut=np.zeros(z.shape,bool)
 for i in (0,1):l,u=frame(cuts[i][0],xx,yy);d=cutlen(i);on_cut|=(l>-1)&(l<d+1)&(abs(u)<shortcut_width(i,np.clip(l,0,d))+1.5)
 for k in range(12):
  gy,gx=np.gradient(z,STEP);bad=(np.hypot(gx,gy)>.66)&(e>1)&~gap_&~on_cut
  if not bad.any():break
  soft=np.clip(gaussian_filter(bad.astype(float),3)*8,0,1)*ease(.5,3,e)*~gap_*~on_cut;z+=soft*(gaussian_filter(z,4)-z)
  for i in (0,1):
   l,u=frame(cuts[i][0],xx,yy);d=cutlen(i);end=np.minimum(l,d-l);half=shortcut_width(i,np.clip(l,0,d));z+=((l>-1)&(l<d+1))*ease(-1,4,end)*ease(half+5,half+1.5,abs(u))*np.minimum(0,deck(i,np.clip(l,0,d),np.clip(u,-half,half),0.)-.15-z)
 z+=ease(4,1.5,e)*np.minimum(0,surf-.18-z)
 gy,gx=np.gradient(z,STEP);slope=np.hypot(gx,gy)
 col=lambda c:np.array(list(bytes.fromhex(c)))/255.
 C=np.zeros((*z.shape,3))+col('c4cbc4');k=ease(.25,.75,slope)[...,None];C+=(col('9aa39c')-C)*k
 edge=(ease(3.2,.2,e)*ease(-3,-1,e))[...,None];C+=(col('b5b0a8')-C)*.7*edge
 for i,(p,_,_,_,gap) in enumerate(jumps):
  l,u=frame(p,xx,yy);wet=(abs(l-gap/2)<gap/2+20)*(abs(u)<REACH[i])*ease(2.4,1.,z-(float(grade(p+gap))-BED[i]));C+=(col('8fb7c4' if i==0 else '7d838c')-C)*wet[...,None]
 return dict(x=xx,y=yy,z=z,S=S,D=dist,E=e,rgb=np.clip(C,0,1),slope=slope)
if __name__=='__main__':
 q=build();np.savez('work/land.npz',**{k:v.astype('f4') for k,v in q.items()});z=q['z'];print('grid',z.shape,'heights',round(float(z.min()),1),round(float(z.max()),1))
 # Steep ground a car can get to: up to 6 m past the shoulder it may drive freely, then the game puts it back. The gaps are left out.
 gap=np.zeros(z.shape,bool)
 for i,(p,*_,g) in enumerate(jumps):l,u=frame(p,q['x'],q['y']);gap|=(l>-26)&(l<g+14)&(abs(u)<REACH[i]+4)
 deg=np.degrees(np.arctan(q['slope']))
 for name,k in (('road and edge',(q['E']<6)&~gap),('6 to 40 m beside it',(q['E']>=6)&(q['E']<40)&~gap),('farther',(q['E']>=40)&~gap)):j=np.argmax(np.where(k,deg,0));print(name,'steepest %.1f degrees near station %d, %.0f m off; over 36: %.2f %%'%(deg.flat[j],q['S'].flat[j],q['E'].flat[j],100*(deg[k]>36).mean()))
 from PIL import Image
 gy,gx=np.gradient(z,STEP);nz=1/np.sqrt(1+gx**2+gy**2);sh=np.clip((-gx*-.55-gy*.5+.67)*nz,0,1)*.85+.35;im=np.clip(q['rgb']*sh[...,None],0,1);im[q['D']<width(q['S'])]*=np.array([1.,.9,.75]);im[(deg>36)&~gap]=(1,0,0);Image.fromarray((im[::-1]*255).astype('u1')).save('work/land.png')
