# Paints the picture for the nightcap and the ZZZ: maps/Sleep.png and maps/Sleep_ORM.png, 1024 px. Needs Pillow and NumPy
import os,random
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import SLEEP
FONT='../../screens/fonts/BowlbyOne-Regular.ttf';rnd=np.random.default_rng(5);random.seed(5)
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4))
sheet=Image.new('RGB',(2048,2048),hx('1b3fa8'));orm=Image.new('RGB',(2048,2048),(255,205,0))
def put(n,a,rough):
 x,y,w,h=SLEEP[n];im=a if isinstance(a,Image.Image) else Image.fromarray(np.uint8(np.clip(a,0,255)));sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y));orm.paste((255,round(rough*255),0),(x,y,x+w,y+h))
def grad(w,h,a,b):t=np.linspace(1,0,h)[:,None,None];return np.repeat(np.array(hx(a))[None,None]*(1-t)+np.array(hx(b))[None,None]*t,w,1).astype(np.float32)
# knitted stripes: along the picture's height runs the length of the cap, from the cuff at the bottom to the bobble at the top
w,h=1024,1024;v=(np.arange(h)[::-1]+.5)/h;u=(np.arange(w)+.5)/w;U,V=np.meshgrid(u,v)
N=9;band=np.floor(V*N+.035*np.sin(U*tau*2)).astype(int)%2;blue,cream=np.array(hx('1d4fd0')),np.array(hx('fff1d2'));A=np.where(band[...,None]==0,blue,cream).astype(np.float32)
f=V*N+.035*np.sin(U*tau*2);f=f-np.floor(f);A*=(1-.20*np.exp(-np.minimum(f,1-f)*16))[...,None]
s=48;c=(U*s)%1;k=np.abs(c-.5)*2;row=(V*62+k*.55)%1;stitch=.5+.5*np.cos((row-.5)*tau);gap=np.exp(-((1-k)*5)**2)+np.exp(-(k*7)**2)*.5
A*=(.86+.17*stitch-.16*gap)[...,None];put('sock',A,.86)
def wool(n,a,b,c,strokes,L):
 im=Image.fromarray(np.uint8(grad(512,512,a,b)));d=ImageDraw.Draw(im)
 for i in range(strokes):
  x,y,t,l=random.uniform(-20,530),random.uniform(-20,530),random.uniform(0,tau),random.uniform(.5,1)*L;q=random.random();col=hx(c) if q<.34 else hx(b) if q<.75 else hx(a);d.arc((x-l,y-l,x+l,y+l),degrees(t),degrees(t)+random.uniform(50,130),fill=col,width=random.choice((3,4,5)))
 put(n,im.filter(ImageFilter.GaussianBlur(.8)),.95)
wool('fluff','d8ccb4','fff8e6','ffffff',1500,24);wool('bobble','e08a0c','ffcf3a','ffe98c',1700,30)
put('zface',grad(256,256,'ffc21c','ffe873'),.45);put('zside',grad(256,256,'0a1746','142a78'),.5);put('inside',grad(64,64,'0b1640','14245c'),.95);put('cord',grad(64,64,'e8d6a8','fff1cc'),.8)
# the door hanger from the hotel
im=Image.new('RGB',(1024,1792),hx('ff4f8b'));d=ImageDraw.Draw(im);d.rounded_rectangle((44,44,980,1748),90,outline=hx('fff6e0'),width=22)
def t(y,s,q,c='fff6e0'):d.text((512,y),q,font=ImageFont.truetype(FONT,s),anchor='mm',fill=hx(c),stroke_width=10,stroke_fill=hx('7a0f3c'))
d.ellipse((332,120,692,480),fill=hx('fff0a0'));d.ellipse((430,90,760,420),fill=hx('ff4f8b'))
t(700,250,'DO');t(960,250,'NOT');t(1210,148,'DISTURB');t(1420,92,'(I AM A TOWER)','ffe45a');d.line((300,1580,724,1580),fill=hx('fff6e0'),width=16)
put('tag',im,.5)
sheet.resize((1024,1024),Image.Resampling.LANCZOS).save('maps/Sleep.png');orm.resize((1024,1024)).save('maps/Sleep_ORM.png');print('painted')
