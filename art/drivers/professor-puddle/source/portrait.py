offset=H*Z-49*Y;bn='head';group='Portrait'
def pivot(key,p,axis,parent='head'):
 global bn
 bn=key;bind[key]=(V(p)+offset,V(p)+offset+axis,parent)
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:v.y+=-18*exp(-((x-129)/39)**2-((z+48)/32)**2)+4*exp(-((x-91)/12)**2-((z+78)/18)**2)
 return v
body(profile,'face',40,vs=[(r[0]+177)/362 for r in profile],extra=cheeks)
ball((0,-182,-37),(37,42,31),'nose',16,8)
ball((-5,-220,-27),(14,4,6),'tan',8,4)
for d in [-1,1]:
 ball((d*21,-212,-49),(6,4,5),'line',7,4)
# A small tuft of statically charged hair
for i in range(4):
 tube([(-64+i*21,-114,155),(-62+i*26,-135,145),(-46+i*26,-157,134),(-25+i*25,-171,112-i*4)],[18,25,21,0],'hair',9,Y)
for d,side in [(-1,'.R'),(1,'.L')]:
 bn='head'
 for i in range(3):
  tube([(d*154,-56,88-i*36),(d*165,-82,66-i*33),(d*170,-90,53-i*33),(d*171,-113,34-i*35)],[26,32,25,0],'hair',8,Y)
 C=V((d*75,-160,11));Q=R('Z',d*17)
 def at(x,y,z):return C+Q@V((d*x*.91,y,z*.93))
 pivot('eye'+side,C,Z*46)
 ball(at(-3,-8,0),(50,39,50),'brow',14,8,Q)
 ball(at(-4,-13,-1),(48,40,48),'white',18,10,Q)
 pivot('iris'+side,C,Z*26)
 prev=[]
 for rr in [0,.43,.75,1]:
  row=[]
  for j in range(18):
   a=j*tau/18;u=rr*cos(a);v=rr*sin(a);x=u*30-8*d;z=v*31+6
   row.append((vert(C+Q@V((x-3.64*d,-55+40*(1-sqrt(max(.01,1-(x/48)**2-(z/48)**2))),z-.93))),(.5+.5*u,.5+.5*v)))
   if rr==0:break
  if prev:
   for j in range(18):
    ix=dict([prev[(j-1)%len(prev)],row[j-1],row[j],prev[j%len(prev)]])
    face(list(ix),'iris',list(ix.values()))
  prev=row
 bn='head'
 def lens(a,r,y):return at(69*r*cos(a),y,69*r*sin(a))
 angles=[j*tau/28 for j in range(28)]
 loop([lens(a,1,-43) for a in angles],9,'ink',8,Q@Y)
 loop([lens(a,.92,-47) for a in angles],3,'brass',5,Q@Y)
 tube([lens(a,.92,-50) for a in [1.96,2.18,2.45,2.6]],[0,4,4,0],'ice',5,Y)
 tube([at(68,-41,0),at(80,-32,-1),at(92,6,-14)],[11,10,9],['brass','deep'],8,Z)
 pivot('brow'+side,at(0,0,86),Z*34)
 h=12*d
 tube([at(-66,-5,74+h),at(-41,-9,88+h),at(-13,-12,99+h),at(18,-6,97+h),at(50,10,77+h)],[(4,5),(13,17),(17,18),(16,15),(0,0)],'hair',9,Y)
bn='head'
tube([(-25,-206,10),(-14,-215,18),(0,-217,19),(14,-215,18),(25,-206,10)],7,'ink',8,Y)
