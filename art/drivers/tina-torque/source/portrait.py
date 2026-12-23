offset=H*Z-11*Y;bn='head';group='Portrait'
def pivot(key,p,axis,parent='head'):
 global bn
 bn=key;bind[key]=(V(p)+offset,V(p)+offset+axis,parent)
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:v.y+=-18*exp(-((x-129)/39)**2-((z+48)/32)**2)+4*exp(-((x-91)/12)**2-((z+78)/18)**2)
 return v
body(profile,'face',48,vs=[(r[0]+177)/362 for r in profile],extra=cheeks)
ball((0,-182,-29),(29,29,21),'nose',16,8)
ball((-5,-209,-24),(14,4,6),'tan',8,4)
for d in [-1,1]:
 ball((d*16,-205,-37),(4,3,3),'line',7,4)
 ball((d*179,-13,-40),(29,28,41),'nose',11,6)
 ball((d*188,-38,-49),(15,9,19),'line',8,5)
 ball((d*186,-42,-71),15,'gold',9,6)
for d,side in [(-1,'.R'),(1,'.L')]:
 C=V((d*77,-154,-1));Q=R('Z',d*21)
 def at(x,y,z):return C+Q@V((d*x*.91,y,z*.93))
 pivot('eye'+side,C,Z*46)
 ball(at(-3,-8,0),(50,40,52),'lash',20,10,Q)
 ball(at(-4,-13,-1),(48,40,48),'white',22,12,Q)
 pivot('iris'+side,C,Z*26)
 prev=[]
 for rr in [0,.43,.75,1]:
  row=[]
  for j in range(18):
   a=j*tau/18;u=rr*cos(a);v=rr*sin(a);x=u*32-7*d;z=v*34+4
   row.append((vert(C+Q@V((x-3.64*d,-55+40*(1-sqrt(max(.01,1-(x/48)**2-(z/48)**2))),z-.93))),(.5+.5*u,.5+.5*v)))
   if rr==0:break
  if prev:
   for j in range(18):
    ix=dict([prev[(j-1)%len(prev)],row[j-1],row[j],prev[j%len(prev)]])
    face(list(ix),'iris',list(ix.values()))
  prev=row
 bn='eye'+side
 tube([at(x,y,z) for x,y,z in [(-52,-11,16),(-32,-27,37),(-8,-29,49),(17,-28,45),(38,-24,32),(50,-14,20),(64,-11,32)]],[0,4,6,7,7,6,0],'lash',8,Y)
 for j in range(2):
  tube([at(31+j*9,-26+j*6,36-j*11),at(46+j*7,-24+j*4,41-j*8),at(53+j*12,-18+j*4,52-j*7)],[4,5,0],'lash',6,Y)
 h=d*9
 pivot('brow'+side,at(0,0,63),Z*34)
 tube([at(-51,2,56+h),at(-32,-6,59+h),at(-11,-11,67+h),at(13,-9,72+h),at(31,-5,67+h),at(45,6,58+h)],[2,10,12,10,6,0],'brow',9,Y)
bn='head'
