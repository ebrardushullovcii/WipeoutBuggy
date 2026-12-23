# The repair sticker, drawn in code: the wrench sign that hangs over the tank's garage. python repair.py -> ../repair.png
import os
from math import *
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from finish import finish,R
S=2048;C=S//2;hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4));im=Image.new('RGBA',(S,S));d=ImageDraw.Draw(im)
def disc(r,c,x=C,y=C):d.ellipse((x-r,y-r,x+r,y+r),fill=hx(c)+(255,))
def shade(r,top,bot):
 # disc with the soft top-to-bottom paint of the other stickers
 g=Image.new('RGBA',(S,S));e=ImageDraw.Draw(g)
 for y in range(C-r,C+r):t=(y-C+r)/(2*r);e.line((C-r,y,C+r,y),fill=tuple(round(a*(1-t)+b*t) for a,b in zip(hx(top),hx(bot)))+(255,))
 m=Image.new('L',(S,S));ImageDraw.Draw(m).ellipse((C-r,C-r,C+r,C+r),fill=255);im.paste(g,(0,0),m)
shade(940,'f8553c','b81f1a');disc(760,'8f1512');shade(735,'ffd257','f0980f')
for i in range(16):
 a=tau*i/16;x,y=C+850*cos(a),C+850*sin(a);disc(62,'8f1512',x,y+8);disc(54,'fff4d8',x,y);disc(22,'ffffff',x-14,y-16)
def wrench(grow,off,col):
 m=Image.new('L',(S,S));e=ImageDraw.Draw(m);a=radians(-45);P=lambda u,v:(C+u*cos(a)-v*sin(a)+off,C+u*sin(a)+v*cos(a)+off)
 g=grow;e.polygon([P(-330,-92-g),P(330,-92-g),P(330,92+g),P(-330,92+g)],fill=255)
 for s in(-1,1):
  x,y=P(s*385,0);r=205+g;e.ellipse((x-r,y-r,x+r,y+r),fill=255);q=max(0,88-g);o=1 if s>0 else -1
  b=radians(-45+o*0+(180 if s<0 else 0)+18);Q=lambda u,v:(x+u*cos(b)-v*sin(b),y+u*sin(b)+v*cos(b));e.polygon([Q(-20+g,-q),Q(30+g,-q*1.12),Q(330,-q*1.12),Q(330,q*1.12),Q(30+g,q*1.12),Q(-20+g,q)],fill=0)
 im.paste(Image.new('RGBA',(S,S),hx(col)+(255,)),(0,0),m.filter(ImageFilter.GaussianBlur(3)));return m
wrench(0,26,'c9730c');m=wrench(0,0,'14304c')
# light along the upper edge
e=ImageChops.subtract(m,ImageChops.offset(m,20,24)).filter(ImageFilter.GaussianBlur(5));im.paste(Image.new('RGBA',(S,S),hx('3f7299')+(255,)),(0,0),e)
g=Image.new('L',(S,S));ImageDraw.Draw(g).arc((C-650,C-650,C+650,C+650),198,262,fill=150,width=46);im.paste(Image.new('RGBA',(S,S),(255,255,255,255)),(0,0),g.filter(ImageFilter.GaussianBlur(8)))
finish(im.resize((640,640),Image.LANCZOS)).save(R+'/repair.png')
