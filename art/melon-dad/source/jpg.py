# Turns the finished pictures of work/ into JPGs under 400 KB in renders/
import os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.makedirs(R+'/renders',exist_ok=True)
Image.open(R+'/work/driver.png').convert('RGB').crop((500,320,1100,650)).resize((1800,990),Image.LANCZOS).save(R+'/work/far-away.png')      # three times as big
for a,b in dict(hero='coast',driver='driver',desert='desert',dam='dam',moves='moves',**{'far-away':'far-away','three-looks':'three-looks','close-ups':'close-ups'}).items():
 im=Image.open(R+'/work/%s.png'%a).convert('RGB');im=im.resize((1800,round(im.height*1800/im.width)),Image.LANCZOS) if im.width>1800 else im
 for q in range(93,40,-4):
  im.save(R+'/renders/%s.jpg'%b,quality=q,optimize=True,progressive=True)
  if os.path.getsize(R+'/renders/%s.jpg'%b)<395000:break
 print('RESULT',b,im.size,q,os.path.getsize(R+'/renders/%s.jpg'%b)//1000,'KB')
