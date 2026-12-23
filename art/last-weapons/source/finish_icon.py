# finish_icon.py names...: same trim, colour lift and navy + white edge as weapons-and-items/source/finish_icons.py, plus a comparison strip in work/
import os,sys,numpy as np;from PIL import Image,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.makedirs(R+'/icons',exist_ok=True)
t=open(R+'/../weapons-and-items/source/finish_icons.py').read();exec(t[t.index('def grow'):t.index('for n in N:')])
for n in sys.argv[1:]:
 im=Image.open(R+'/work/icon_%s.png'%n).convert('RGBA');a=np.asarray(im)[...,3];ys,xs=np.where(a>40);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));w,h=im.size;k=(512-54)/max(w,h);p=im.convert('RGBa').resize((round(w*k),round(h*k)),Image.LANCZOS).convert('RGBA');C=Image.new('RGBA',(512,512));C.paste(p,((512-p.size[0])//2,(512-p.size[1])//2))
 x=np.asarray(C).astype(float)/255;al=x[...,3];rgb=x[...,:3];g=rgb.mean(-1,keepdims=True);rgb=np.clip(g+(rgb-g)*1.22,0,1);rgb=np.clip((rgb-.5)*1.05+.515,0,1);navy=np.array([11,27,48])/255;white=np.array([1,.99,.95]);A=grow(al,17);N1=grow(al,11)[...,None];res=rgb*al[...,None]+(navy*N1+white*(1-N1))*(1-al[...,None]);Image.fromarray(np.uint8(np.dstack([res,np.maximum(A,al)]).clip(0,1)*255),'RGBA').save(R+'/icons/'+n+'.png')
I=[R+'/../weapons-and-items/icons/%s.png'%n for n in('shark-pack','rubber-duck-army')]+[R+'/icons/'+f for f in sorted(os.listdir(R+'/icons')) if f.endswith('.png')];W=Image.new('RGB',(300*len(I),380),(24,132,126))
for i,f in enumerate(I):q=Image.open(f);a=q.resize((290,290),Image.LANCZOS);W.paste(a,(300*i+5,5),a);a=q.resize((64,64),Image.LANCZOS);W.paste(a,(300*i+118,305),a)
W.save(R+'/work/icons.png')
