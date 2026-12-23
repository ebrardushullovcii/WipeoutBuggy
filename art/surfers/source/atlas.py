import json,os
from PIL import Image, ImageOps
base=os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
os.chdir(base)
for b,n in enumerate(['surfer','tower-breaker']):
 out=Image.new('RGB',(2048,2048),'#553440')
 orm=Image.new('RGB',out.size,(255,140,0))
 rects={'skin'+str(b):(1536,1024,512,256) if b else (0,1280,1024,512),'face'+str(b):(0,0,1536,768),'short'+str(b):(0,768,1024,512),'eye':(1024,768,512,512)}
 if b:rects.update({'band':(1536,0,512,512),'black':(1536,512,512,512),'jersey':(0,1280,1024,512),'tatau':(1024,1280,768,768)})
 else:rects.update({'gold':(1024,1280,512,512),'deck':(1536,0,512,1664)})
 mats=json.load(open('source/maps/'+n+'.json'));i=0;uv={}
 for name,(tex,col,rough,metal) in mats.items():
  if tex=="band" and not b:continue
  if tex:x,y,w,h=rects[tex]
  else:
   x,y,w,h=(i%8)*128,1792+(i//8)*64,128,64;i+=1
  pad=8
  if not tex:
   im=Image.new('RGB',(w,h),'#'+col)
  else:
   im=Image.open('source/maps/'+tex+'.png').resize((w-2*pad,h-2*pad),Image.Resampling.LANCZOS)
   expanded=Image.new('RGB',(w,h))
   for j in range(-1,2):
    for k in range(-1,2):
     src=im if not j else ImageOps.mirror(im)
     expanded.paste(src if not k else ImageOps.flip(src),(pad+j*im.width,pad+k*im.height))
   im=expanded
  out.paste(im,(x,y))
  orm.paste((255,round(rough*255),round(metal*255)),(x,y,x+w,y+h))
  uv[name]=[(x+pad)/2048,1-(y+h-pad)/2048,(w-2*pad)/2048,(h-2*pad)/2048]
 out.save('source/maps/'+n+'-base.png');orm.save('source/maps/'+n+'-orm.png')
 json.dump(uv,open('source/maps/'+n+'-uv.json','w'))
