# Paints the map of the Dance floor's show, 1024 x 1024 with alpha: the giant record and the beams of light. python paint_show.py
import os
D_=os.path.dirname(os.path.abspath(__file__));t=open(D_+'/paint.py',encoding='utf8').read();exec(t[:t.index("def eye(n,iris=")])
sheet=Image.new('RGBA',(1024,1024),(*hx('0b1b30'),255));R.update(label=(0,0,512,512),groove=(512,0,512,512))
def put(n):x,y,w,h=R[n];sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
# the label in the middle, readable from two sides
canvas('label','0b1b30');ell(256,256,250,250,'ffc21c');ell(256,256,238,238,'f8413a');ell(256,256,132,132,'fff4d8');ell(256,256,122,122,'ff2f86')
for i in range(24):
 a=tau*i/24
 if i%2:poly([(256,256),(256+122*sin(a),256+122*cos(a)),(256+122*sin(a+tau/24),256+122*cos(a+tau/24))],'ff7fb4')
def around(text,r,size,start):
 # letters on a circle, tops outwards
 f=ImageFont.truetype(FONT,int(size*Z));w=[f.getlength(c)/Z for c in text];a=start-sum(w)/r/2
 for c,l in zip(text,w):
  q=a+l/r/2;a+=l/r;g=Image.new('RGBA',(int(90*Z),int(90*Z)));ImageDraw.Draw(g).text((45*Z,45*Z),c,hx('fff4d8'),font=f,anchor='mm',stroke_width=int(5*Z),stroke_fill=hx('0b1b30'));g=g.rotate(-degrees(q),Image.Resampling.BICUBIC);im.paste(g,(int((256+r*sin(q)-45)*Z),int((256-r*cos(q)-45)*Z)),g)
for a in(0,pi):around('DROP THE BASS',186,56,a)
for a in(pi/2,-pi/2):poly(starpts(256+186*sin(a),256-186*cos(a),26),'ffc21c')
put('label')
# vinyl: across is once round the record, up is from the middle to the rim. Two bright and two coloured shines make the turning visible
canvas('groove','10182a')
for x in range(0,W,2):
 u=x/W;k=max(0,cos(2*tau*u))**14;q=max(0,cos(2*tau*u-pi*.62))**22;c=mix(mix('141c30','8fa6d8',k*.85),('ff2f86' if u<.5 else '12d8c4'),q*.9);d.line((x,0,x,H),c,2)
for j in range(0,64):y=j*8+4;d.line((0,y*Z,W,y*Z),mix('070c18','1c2742',(j%5)/5),int((1.6 if j%8 else 5)*Z))
put('groove')
# beams: bright at the foot, gone at the top. Alpha does the fading
A=np.asarray(sheet).copy()
for i,c in enumerate(('ff5a3c','ffc21c','12d8c4','ff4fa0','8fe02a')):
 h=np.linspace(1,0,512)[:,None];a=np.repeat(h**.8,102,1);w=(h**5)*.55;base=np.array(hx(c),float)
 A[512:,i*102:(i+1)*102,:3]=np.uint8((base[None,None]*(1-w[...,None])+255*w[...,None]).clip(0,255));A[512:,i*102:(i+1)*102,3]=np.uint8(a[::-1]*255)
Image.fromarray(A).save(D_+'/maps/Super_Show.png')
