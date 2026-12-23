group='Haircut'
ball((0,34,58),(193,166,144),'hair',34,18)
ball((0,5,71),(194,154,131),'hair',30,14)
# Neat back and sides. The barber asked what he wanted and he said "normal"
for i in range(-6,7):
 t=i*.235
 path=[(sin(t)*r,30+cos(t)*r*.94,z)for r,z in [(163,28),(163,-10),(161,-44),(157,-72),(163,-88)]]
 tube(path,[34,37,33,24,0],'hair',10,V((sin(t),cos(t),0)))
for d in [-1,1]:
 for i in range(3):
  tube([(d*x,y+i*25,z-i*9)for x,y,z in [(160,-88,104),(170,-80,66),(175,-82,34),(173,-90,6),(170,-93,-16)]],[22,28,25,17,0],'hair',10,X)
# Side parting, combed this morning
for i in range(7):
 u=i/6
 tube([(74-14*u,-62+u*62,170+14*u),(28-10*u,-112+u*70,172+13*u),(-52,-134+u*74,157+14*u),(-122,-122+u*76,124+14*u),(-166,-95+u*78,82+9*u)],[17,31,35,30,4],'hair',11,Y)
for i in range(4):
 u=i/3
 tube([(78-6*u,-60+u*70,170+12*u),(116,-92+u*76,150+14*u),(154,-88+u*80,108+12*u),(172,-78+u*76,68)],[17,27,25,4],'hair',11,Y)
tube([(66,-118,146),(30,-140,140),(-22,-157,124),(-74,-158,106),(-112,-150,112)],[14,24,25,17,0],'hair',11,Y)
# The one that never listens
pivot('cowlick',(-26,66,176),Z*70)
for x,y,h,w in ((0,0,82,20),(-19,9,62,17),(17,10,50,15)):
 tube([(-26+x,66+y,166),(-28+x*1.3,74+y,166+h*.5),(-20+x*1.8,86+y*1.6,166+h*.86),(-2+x*2.2,98+y*2,166+h)],[w,w*.95,w*.6,0],'hair',11,Y)
# A yellow note on the back of his head. Nobody has told him
group='Sticky note'
pivot('note',(0,151,167),V((0,40,-55)))
bind['curl']=(V((0,203,60))+offset,V((0,214,20))+offset,'note')
N=[(0,152,170),(0,181,143),(0,201,107),(0,211,68),(0,221,32),(0,242,4)]
for side_ in (0,1):
 rows=[]
 for i,(x,y,z) in enumerate(N):
  v=1-i/5;row=[]
  for j in range(5):
   u=j/4;w=86;xx=(u-.5)*2*w
   sag=-abs(xx/w)**2*(13 if i<4 else 5)+(9*(u-.5) if i==5 else 0)
   nrm=V((0,.55+.09*i,.8-.16*i)).normalized()*(3 if side_ else 0)
   row.append(vert(V((xx,y+sag,z+(6 if i==5 and j==0 else 0)))+nrm,'note' if i<3 else mix('note','curl',.5) if i==3 else 'curl'))
   if i and j:
    # seen from behind, his left is on the left
    a,b=1-(j-1)/4,1-j/4;p=1-(i-1)/5
    ids=[rows[-1][j-1],rows[-1][j],row[j],row[j-1]]
    face(ids,'note' if side_ else 'noteside',[(a,p),(b,p),(b,v),(a,v)],flip=not side_)
  rows.append(row)
# INTERN badge. It hangs on his chest until somebody drives
group='Badge';offset=Z*0
bind['cord']=(V((0,-136,660)),V((0,-200,608)),'chest')
bind['card']=(V((0,-200,608)),V((0,-213,512)),'chest')
for d in [-1,1]:
 tube([(d*62,-136,654),(d*46,-160,640),(d*25,-184,623),(d*5,-199,611)],[(3.4,10)]*4,'cord',7,V((d*.7,0,.7)),[mix('collar','cord'),'cord','cord',mix('cord','card')],k=.6)
bn='card'
ball((0,-200,608),(12,7,13),'steel',10,6)
tube([(0,-203,603),(0,-208,593),(0,-211,582)],[(9,4),(9,4),(8,3)],'steel',7,X)
C=V((0,-211,511));w,h=66,73
rings([(C+Y*y,X*(w*k),Z*(h*k))for y,k in [(7,.95),(5,1),(-5,1),(-7,.95)]],'cardedge',28,k=.34)
for sgn in (-1,1):
 ix=[vert(C+V((x*w*.9,sgn*8.6,z*h*.9)))for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 face(ix,'badge',[(0,0),(1,0),(1,1),(0,1)] if sgn<0 else [(1,0),(0,0),(0,1),(1,1)],flip=sgn>0)
