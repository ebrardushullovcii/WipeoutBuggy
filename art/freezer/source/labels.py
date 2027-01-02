from PIL import Image, ImageDraw, ImageFont
import os, math
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S=3
cream='#fff5dc';navy='#142e50';deep='#255773'
def font(name,size):return face(name,size*S)
def box(x,y,r):return ((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S)
def label(x,y,t,f,size,fill,align='mm',stroke=0,c=navy):
 ft=font(f,size);a,b,q,h=d.textbbox((0,0),t,font=ft)
 d.text((x*S-((a+q)/2 if align=='mm' else a),y*S-(b+h)/2),t,fill,font=ft,stroke_width=stroke*S,stroke_fill=c)
def rule(x1,x2,y,w,c):d.line((x1*S,y*S,x2*S,y*S),c,w*S)
for path,title,labels,col in [('blizzard','BLIZZARD',['Deep chill','Icy roads','Giant snowballs','Snowmen','Snowstorm','Ice Age'],'#078597'),('beam','ICE BEAM',['Longer range','Longer freeze','Constant beam','Double damage','Ice burst','Absolute Zero'],'#4156ab')]:
 im=Image.open('work/path-'+path+'.png').convert('RGB')
 if im.width!=1600: continue
 layer=Image.new('RGBA',(im.width*S,im.height*S))
 d=ImageDraw.Draw(layer)
 x=65
 label(x+3,144,title,'Archivo Black',93,navy,'left',5)
 label(x,136,title,'Archivo Black',93,cream,'left',5)
 label(x+2,54,'W I P E O U T   B U G G Y     /     F R E E Z E R','Barlow',19,navy,'left')
 for j,cx in enumerate([-28.43,-17.51,-6.59,4.33,15.68,28.49]):
  x=round(800+cx*1600/72.9)
  for y,r,color in [(829,37,navy),(825,35,navy),(825,31,cream),(825,28,col if j<5 else '#e94a27')]:d.ellipse(box(x,y,r),color)
  label(x,825,str(j+1),'Archivo Black',36,cream)
  label(x,902,labels[j],'Barlow',30,navy)
 layer=layer.resize(im.size,Image.Resampling.LANCZOS)
 im.paste(layer,(0,0),layer)
 im.save('renders/path-'+path+'.png')
 im.resize((1080,675),Image.Resampling.LANCZOS).save('work/labels-'+path+'.png')
