# trim, fit, outline, and tile. Pillow + NumPy.
import os,numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=['personal-wave','shark-pack','beach-ball','coconut-mortar','rubber-duck-army','boomerang-surfboard','water-balloon','banana-board','mini-wave','seagull-thief','more-at-once','bigger-area','faster-firing','speed-is-power','air-time','giant-mode'];os.makedirs(R+'/icons',exist_ok=True);out={}
def grow(a,r):
 # round dilation, supersampled by blur + threshold
 im=Image.fromarray(np.uint8(a*255));S=im.size[0]*2;im=im.resize((S,S),Image.LANCZOS);k=np.asarray(im)>90;y,x=np.ogrid[-2*r:2*r+1,-2*r:2*r+1];D=np.zeros((S,S),bool)
 pts=[(int(round(2*r*np.sin(t))),int(round(2*r*np.cos(t)))) for t in np.linspace(0,2*np.pi,48,endpoint=False)]+[(0,0)]+[(int(round(r*np.sin(t))),int(round(r*np.cos(t)))) for t in np.linspace(0,2*np.pi,24,endpoint=False)]
 for dy,dx in pts:D|=np.roll(np.roll(k,dy,0),dx,1)
 return np.asarray(Image.fromarray(np.uint8(D*255)).filter(ImageFilter.GaussianBlur(1.6)).resize(im.size and (S//2,S//2),Image.LANCZOS))/255.
for n in N:
 f=R+'/work/icons_raw/'+n+'.png'
 if not os.path.exists(f):   # not rendered this time: keep the finished one
  g=R+'/icons/'+n+'.png'
  if os.path.exists(g):out[n]=Image.open(g).convert('RGBA')
  continue
 im=Image.open(f).convert('RGBA');a=np.asarray(im)[...,3];ys,xs=np.where(a>40);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));w,h=im.size;k=(512-2*27)/max(w,h);p=Image.fromarray(np.asarray(im)).convert('RGBa').resize((max(1,round(w*k)),max(1,round(h*k))),Image.LANCZOS).convert('RGBA');C=Image.new('RGBA',(512,512));C.paste(p,((512-p.size[0])//2,(512-p.size[1])//2))
 x=np.asarray(C).astype(float)/255;al=x[...,3];rgb=x[...,:3]
 g=rgb.mean(-1,keepdims=True);rgb=np.clip(g+(rgb-g)*1.22,0,1);rgb=np.clip((rgb-.5)*1.05+.515,0,1)
 navy=np.array([11,27,48])/255;white=np.array([1,.99,.95])
 A=grow(al,17);N1=grow(al,11)[...,None];res=rgb*al[...,None]+(navy*N1+white*(1-N1))*(1-al[...,None]);F=np.dstack([res,np.maximum(A,al)]);out[n]=Image.fromarray(np.uint8(F.clip(0,1)*255),'RGBA');out[n].save(R+'/icons/'+n+'.png')
W=Image.new('RGB',(1600,1000),'#173a52');d=ImageDraw.Draw(W)
for y in range(1000):t=y/999;d.line((0,y,1600,y),tuple(round(a*(1-t)+b*t) for a,b in zip((30,92,112),(16,40,66))))
F=lambda s:face('Archivo Black',s);cards=[(38,120,128),(226,96,40)]
G=[('WEAPONS',N[:6],(24,132,126)),('RACE ITEMS',N[6:10],(226,104,36)),('EFFECTS',N[10:],(94,66,168))]
def cell(n,x,y,s,c):
 d.rounded_rectangle((x,y,x+s,y+s),22,c,(255,244,216),4);i=out.get(n)
 if i:q=i.resize((s-14,s-14),Image.LANCZOS);W.paste(q,(x+7,y+7),q)
 d.text((x+s/2,y+s+15),n.replace('-',' ').upper(),(255,244,216),font=F(12),anchor='mm')
s=212;g=(1600-6*s)//7;y=48
for t,L,c in G:
 pass
rows=[N[:6],N[6:10],N[10:]];sz=212
d.text((g,22),'WEAPONS',(255,206,84),font=F(20),anchor='lm');[cell(n,g+i*(s+g),40,s,G[0][2]) for i,n in enumerate(rows[0])]
d.text((g,296),'RACE ITEMS',(255,206,84),font=F(20),anchor='lm');[cell(n,g+i*(s+g),314,s,G[1][2]) for i,n in enumerate(rows[1])]
d.text((g,570),'EFFECTS',(255,206,84),font=F(20),anchor='lm');[cell(n,g+i*(s+g),588,s,G[2][2]) for i,n in enumerate(rows[2])]
x0=g+4*(s+g);d.text((x0,340),'Icons are 512 x 512 PNG',(255,244,216),font=F(17),anchor='lm');d.text((x0,368),'with transparent backgrounds.',(255,244,216),font=F(17),anchor='lm');d.text((x0,410),'Below: every icon at',(255,206,84),font=F(17),anchor='lm');d.text((x0,438),'exactly 64 x 64 pixels.',(255,206,84),font=F(17),anchor='lm')
d.text((g,848),'64 PX',(255,206,84),font=F(20),anchor='lm')
px=(1600-2*g-64)/15
for y,c in((866,(21,44,70)),(930,(122,176,72))):
 d.rectangle((0,y,1600,y+64),c)
 for i,n in enumerate(N):
  if n in out:q=out[n].resize((64,64),Image.LANCZOS);W.paste(q,(round(g+i*px),y),q)
W.save(R+'/'+os.getenv('OUT','work')+'/icons.png')
