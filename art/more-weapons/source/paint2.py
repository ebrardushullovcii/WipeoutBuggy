# Art for the bubble blower, meteor landing and fire trail. Runs inside paint.py
canvas('spots','fff3cf')
for y in range(H):
 v=1-y/H;d.line((0,y,W,y),mix(mix('fffbe6','ffe19a',min(1,v/.42)),mix('ffb42a','e8780c',max(0,(v-.45)/.55)),min(1,max(0,(v-.36)/.12))))
for i in range(70):
 x,y=random.uniform(0,512),random.uniform(8,250);r=random.uniform(7,19)*(1.1-y/420)
 if abs(x-256)<70 and y>120:continue
 for q in(0,-512,512):ell(x+q,y,r,r*.9,'8f4310');ell(x+q-r*.15,y-r*.15,r*.72,r*.62,'a8561a')
for i in range(26):x,y=random.uniform(0,512),random.uniform(262,300);r=random.uniform(4,8);ell(x,y,r,r,'e8960f')
stamp('spots',.3,0,2)
canvas('film','cfefff')
for y in range(H):
 t=y/H;d.line((0,y,W,y),mix(mix('ff9ccb','9fe8ff',min(1,t*2)),mix('9fe8ff','fff2a0',max(0,t*2-1)),0 if t<.5 else 1))
for i,c in enumerate(('ff7ab8','6fdcff','ffe36a','8effd2','ff9ccb','7fd4ff')):line(bez((-20,30+40*i),(70,-10+44*i),(170,90+38*i),(280,20+42*i)),c,13)
stamp('film',.05,0,.4)
canvas('sticker','fff4d8');rect(0,0,384,12,'f8413a');rect(0,372,384,384,'f8413a');rect(0,0,12,384,'f8413a');rect(372,0,384,384,'f8413a')
txt(192,62,70,'THIS WAY UP','0b1b30');rect(40,108,344,116,'0b1b30')
for s in(-1,1):x=192+s*82;poly([(x,132),(x+54,200),(x+24,200),(x+24,272),(x-24,272),(x-24,200),(x-54,200)],'f8413a')
rect(40,288,344,296,'0b1b30');txt(192,334,44,'HANDLE WITH CARE','0b1b30');stamp('sticker',.5,0,4)
exec(open('paint3.py').read()) if os.path.exists('paint3.py') else None
