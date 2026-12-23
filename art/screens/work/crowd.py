import numpy as np,cv2,json,random,os,glob
from PIL import Image,ImageEnhance,ImageFilter,ImageDraw
A='../../';O='../img/'
def tone(i,c=1.12,s=1.18,b=1.0):
    a=i.getchannel('A');r=i.convert('RGB');r=ImageEnhance.Contrast(r).enhance(c);r=ImageEnhance.Color(r).enhance(s);r=ImageEnhance.Brightness(r).enhance(b);r.putalpha(a);return r
def trim(i):
    bb=i.getchannel('A').point(lambda v:255 if v>16 else 0).getbbox();return i.crop(bb)
# crowd composite
def crowd(bg,car,carpos,carbase,hor,ppm,cx,out,N,zmax=7,wave=False,seed=4):
    random.seed(seed);S=Image.open(bg).convert('RGBA');spr={k:[tone(trim(Image.open(f'sprites/{k}-{y}.png'))) for y in(145,180,215,250,35)] for k in('surfer','breaker')}
    K=carbase-hor;L=[]
    while len(L)<N:
        z=(random.random()*(zmax**1.7-1.18**1.7)+1.18**1.7)**(1/1.7);y=hor+K/z;X=random.uniform(-7.6,7.6)*max(z,.9);x=cx+X*ppm/z
        if not -60<x<1660:continue
        if z<1.9 and abs(x-(carpos[0]+190))<330/z+20:continue
        k='breaker' if random.random()<.07 else 'surfer';L.append((z,x,y,k))
    L.sort(key=lambda t:-t[0]);sh=Image.new('RGBA',S.size,(0,0,0,0));d=ImageDraw.Draw(sh)
    for z,x,y,k in L:
        s=ppm/z*(2.0 if k=='surfer' else 2.9);d.ellipse((x-s*.32,y-s*.09,x+s*.45,y+s*.07),fill=(60,30,20,120))
    S.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    C=Image.open(car).convert('RGBA');done=False
    def docar():
        if wave:
            w=Image.open('cuts/waveback.png').convert('RGBA');w=w.resize((980,int(w.height*980/w.width)),Image.LANCZOS);S.alpha_composite(w,(carpos[0]+190-490,int(carbase-w.height+30)))
        S.alpha_composite(C,carpos)
    for z,x,y,k in L:
        if z<1.02 and not done:docar();done=True
        s=ppm/z*(2.0 if k=='surfer' else 2.9);i=random.choice(spr[k][:4] if random.random()<.88 else spr[k]);w=int(i.width*s/i.height);h=int(s)
        if h<8:continue
        i=i.resize((w,h),Image.LANCZOS)
        fly=random.random()<.05 and 1.3<z<4
        if fly:i=i.rotate(random.uniform(40,320),expand=True,resample=Image.BICUBIC);y-=random.uniform(.8,2.6)*ppm/z*1.6
        # distance haze
        f=min(.35,(z-1)*.05)
        if f>0:
            v=Image.new('RGBA',i.size,(214,190,160,255));v.putalpha(i.getchannel('A'));i=Image.blend(i,v,f)
        px,py=int(x-i.width/2),int(y-i.height)
        S.paste(i,(px,py),i)
    if not done:docar()
    for f,x,y,h,m in [('wduck',1235,985,120,1),('wduck',1150,1000,130,0),('wduck',700,1000,125,0)]:
        i=tone(trim(Image.open(f'cuts/{f}.png').convert('RGBA')),1.1,1.15);i=i.resize((int(i.width*h/i.height),h),Image.LANCZOS)
        if m:i=i.transpose(Image.FLIP_LEFT_RIGHT)
        S.paste(i,(x-i.width//2,y-h),i)
    S.convert('RGB').save(out,quality=92)
crowd(A+'map-coast/renders/tank.png','cuts/car-tank.png',(787,592),925,618,120,800,O+'bg/late.jpg',420)
