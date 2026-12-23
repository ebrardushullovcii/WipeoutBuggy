"""The plan from above, drawn straight from the map's own ground and solids: renders/plan.png, and renders/stages.png with the lake at every stage."""
import json,sys
from math import *
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,map_coordinates
import parts
plan=json.loads(Path('work/map.json').read_text());m=np.load('work/map.npz');X0,X1,Y0,Y1=plan['extent'];S=2
FONT='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
rgb=lambda h:np.array(list(bytes.fromhex(h.strip('#'))))/255.
ny,nx=(Y1-Y0)*S+1,(X1-X0)*S+1;v,u=np.mgrid[0:ny,0:nx]/S
Z=map_coordinates(m['z'].astype(float),[v,u],order=1);C=np.stack([map_coordinates(m['rgb'][...,k],[v,u],order=1) for k in range(3)],-1)
@njit(cache=True)
def raster(T,K,Z,C,x0,y0,s):
 for t in range(len(T)):
  a,b,c=T[t];d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(d)<1e-6:continue
  for j in range(max(0,int((min(a[1],b[1],c[1])-y0)*s)),min(Z.shape[0]-1,int((max(a[1],b[1],c[1])-y0)*s)+1)+1):
   for i in range(max(0,int((min(a[0],b[0],c[0])-x0)*s)),min(Z.shape[1]-1,int((max(a[0],b[0],c[0])-x0)*s)+1)+1):
    x=x0+i/s;y=y0+j/s;p=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d;q=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d
    if p<-1e-6 or q<-1e-6 or p+q>1+1e-6:continue
    z=p*a[2]+q*b[2]+(1-p-q)*c[2]
    if z>Z[j,i]:Z[j,i]=z;C[j,i]=K[t]
for n,p,f,c in parts.solids(plan):
 t=parts.triangles(f);first=[q[0] for q in f];own=dict(zip(first,range(len(first))));raster(p[t],np.array([rgb(c[q[0]]) for q in t]),Z,C,X0,Y0,S)
gy,gx=np.gradient(Z,1/S);N=np.stack([-gx,-gy,np.ones_like(Z)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);sun=np.array([-.55,.5,.67]);sun/=np.linalg.norm(sun)
shade=np.ones_like(Z)                                                    # shadows from the north-west
jj,ii=np.mgrid[0:ny,0:nx]
for k in range(2,150,3):
 h=Z[np.clip((jj+k*.67).astype(int),0,ny-1),np.clip((ii-k*.74).astype(int),0,nx-1)];shade=np.minimum(shade,np.clip(1-(h-Z-k/S*.9)/1.2,.5,1))
light=.42+.78*np.clip(N@sun,0,1)*gaussian_filter(shade,.8)
def scene(L):
 out=C*light[...,None];d=np.clip(L-Z,0,40);w=(d>0)[...,None]
 deep=np.array([.55,.93,.88])*np.exp(-d/2.2)[...,None]+np.array([.05,.42,.68])*(1-np.exp(-d/2.2))[...,None];a=(1-np.exp(-d/1.7))[...,None]*.92
 out=np.where(w,out*(1-a)+deep*a,out);out=np.where(((d>0)&(d<.35))[...,None],.35*out+.65,out);return Image.fromarray((np.clip(out[::-1],0,1)*255).astype('u1'))
ink,cream,gold,mint,orange='#15283b','#ffefd4','#ffc33e','#41edd5','#ff7842';face=lambda n:ImageFont.truetype(FONT,n)
def draw(L,k,full=True):
 im=scene(L);top=110 if full else 0;W,H=im.size;out=Image.new('RGB',(W,H+(190 if full else 0)),ink);out.paste(im,(0,top));p=ImageDraw.Draw(out)
 xy=lambda q:np.array([(q[0]-X0)*S,top+(Y1-q[1])*S]);T=lambda a,s,n,c=cream,an='mm':p.text(tuple(map(float,a)),s,font=face(n),fill=c,anchor=an)
 def dot(a,r,c,o=ink,b=3):p.ellipse([*(a-r),*(a+r)],fill=c,outline=o,width=b)
 def tag(q,s,shift,c=cream,n=20):
  a=xy(q);b=a+shift;l=face(n).getlength(s)/2+12;b[0]=min(max(b[0],l+4),W-l-4);p.line([*a,*b],fill=ink,width=4);dot(a,5,c,ink,2);p.rounded_rectangle([b[0]-l,b[1]-17,b[0]+l,b[1]+17],9,fill=ink);T(b,s,n,c)
 def arrow(a,b,z,c):
  d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]])
  for g,col in ((1.45,ink),(.95,c)):p.polygon([tuple(map(float,a+z*g*(d*i+n*j))) for i,j in ((1.5,0),(-1,-1),(-.5,0),(-1,1))],fill=col)
 for r,q in enumerate(plan['roads']):
  if not full and r>k:continue
  for i in range(20,len(q)-10,12):dot(xy(q[i]),3,ink,ink,1)
  for i in range(60,len(q)-30,110):arrow(xy(q[i]),xy(q[i+6]),12,cream)
  dot(xy(q[0]),19,ink,cream,3);T(xy(q[0]),str(r+1),22)
 for r,x,y,t,g in plan['sites']:
  a=xy((x,y));p.polygon([tuple(map(float,a+np.array([cos(t+w),-sin(t+w)])*11.3)) for w in (np.arange(4)+.5)*pi/2],fill=mint if g else gold,outline=ink,width=2)
 if not full:T((20,34),'WAVE %d'%plan['from_wave'][k],44,'white','lm');return out
 for n,x,y,z in plan['loot']:
  a=xy((x,y));p.polygon([tuple(map(float,a+b)) for b in ((0,-14),(12,0),(0,14),(-12,0))],fill=gold,outline=ink,width=3)
 for x,y,_ in plan['resets']:dot(xy((x,y)),4,cream,ink,2)
 for i in range(12,len(plan['arrival'])-20,16):dot(xy(plan['arrival'][i]),3,orange,ink,1)
 x,y=plan['plug'][:2];a,b=xy((x,y)),xy(plan['catch'])
 for t in np.arange(0,1,.03):p.line([*(a+(b-a)*t),*(a+(b-a)*(t+.017))],fill=ink,width=8);p.line([*(a+(b-a)*t),*(a+(b-a)*(t+.017))],fill=mint,width=4)
 arrow(b-(b-a)/np.linalg.norm(b-a)*20,b,13,mint)
 for r,s in enumerate(((-70,-44),(80,-34),(-96,-30),(-96,-34))):tag(plan['roads'][r][0],'%d  %s'%(r+1,plan['names'][r].upper()),s)
 for s,q,d in (('TANK',(0,0),(-88,40)),('SUNKEN TOWN',(-40,146),(-120,-46)),('PLUGHOLE',(x,y),(110,-60)),('THE KING\'S WAVE STANDS HERE',(-150,Y1-4),(0,26)),('CREST ROAD, 45 M UP',plan['crest'][620][:2],(-60,86)),('RACE ARRIVES',plan['gate'],(70,-52)),('LONG JUMP',plan['loot'][11][1:3],(100,40)),('ISLAND',(-236,232),(-60,-60))):tag(q,s,np.array(d),orange if s.startswith('THE K') else cream)
 for s,q,d in (('GOLDEN DUCK',plan['duck'],(-60,48)),('DUCK POND',plan['pond'],(96,20)),('WHEEL OF MISFORTUNE',plan['wheel'],(-40,58)),('SANDCASTLE',plan['castle'][:2],(-90,40)),('LEAP OF SHAME',plan['hoops'][2][:2],(-110,30)),('CART WHEEL',plan['cartwheel'],(80,50))):tag(q,s,np.array(d),mint)
 T((34,56),'THE GIANT DAM',54,cream,'lm');T((480,60),'THE KING STEALS THE LAKE',24,orange,'lm');T((W-34,58),'%d SQUARES   •   %d GROUPS   •   12 PICKUPS'%(len(plan['sites']),len(plan['groups'])),22,cream,'rm')
 yk=H+top+40;x=40
 for s,c in (('Single',gold),('Linked',mint),('Loot',gold),('Recovery',cream),('Road',cream),('Plughole flight',mint),('Shrine or secret',mint)):
  if s in('Single','Linked'):p.rectangle([x-10,yk-10,x+10,yk+10],fill=c)
  elif s=='Loot':p.polygon([(x,yk-13),(x+11,yk),(x,yk+13),(x-11,yk)],fill=c)
  elif s=='Road' or 'flight' in s:arrow(np.array([x,yk]),np.array([x+1,yk]),11,c)
  else:dot(np.array([x,yk]),6,c,c)
  T((x+24,yk),s,21,cream,'lm');x+=int(face(21).getlength(s))+72
 p.line([W-190,yk,W-190+50*S,yk],fill=cream,width=5);T((W-78,yk),'50 m',21,cream,'lm');return out
def small(im,name):
 """JPG under 390 KB, so the public repo stays small."""
 for q in range(90,40,-4):
  im.convert('RGB').save('renders/%s.jpg'%name,quality=q,optimize=True,progressive=True)
  if Path('renders/%s.jpg'%name).stat().st_size<390000:break
def sheet():
 """The ten driver's seats on one page: python source/atlas.py seats, after photo.py."""
 names=['The tank, wave 1','Down to the first roof, wave 1','On top of the dam','Under a bridge','Into the Plughole, wave 7','Lake floor, wave 11','Town street, wave 7','From an island, wave 4','Up the dam','The king comes, wave 15'];files=sorted(Path('renders').glob('[0-9][0-9]-*.jpg'));w,h=960,540;out=Image.new('RGB',(2*w+24,5*(h+52)+8),ink);d=ImageDraw.Draw(out)
 for j,(f,n) in enumerate(zip(files,names)):
  x=8+j%2*(w+8);y=j//2*(h+52);d.text((x+10,y+27),n.upper(),font=face(24),fill=cream,anchor='lm');out.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(x,y+50))
 small(out,'driver')
if __name__=='__main__' and 'seats' in sys.argv:                          # after photo.py: its pictures from work/photos, and all ten seats on one page
 for f in sorted([*Path('work/photos').glob('*.png'),*Path('work/corner').glob('*.png')]):small(Image.open(f),f.stem)
 sheet()
elif __name__=='__main__':
 small(draw(plan['levels'][0],0),'plan')
 ims=[draw(L,k,False).resize((nx*5//12,ny*5//12),Image.LANCZOS) for k,L in enumerate(plan['levels'])];w,h=ims[0].size;sheet=Image.new('RGB',(3*w+40,2*h+30),ink)
 for k,i in enumerate(ims):sheet.paste(i,(10+k%3*(w+10),10+k//3*(h+10)))
 p=ImageDraw.Draw(sheet);x,y=20+2*(w+10),30+h+10
 for j,s in enumerate(['The lake drops 5 m','with every new road.','In wave 15 it is empty,','and all of it stands','at the north end','with the king on top.']):p.text((x+20,y+40+j*46),s,font=face(34),fill=cream)
 small(sheet,'stages')
