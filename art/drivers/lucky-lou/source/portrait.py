offset=H*Z-4*Y;bn='head';group='Portrait'
def pivot(key,p,axis,parent='head'):
 global bn
 bn=key;bind[key]=(V(p)+offset,V(p)+offset+axis,parent)
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:v.y+=-18*exp(-((x-129)/39)**2-((z+48)/32)**2)+4*exp(-((x-91)/12)**2-((z+78)/18)**2)
 return v
body(profile,'face',48,vs=[(r[0]+177)/362 for r in profile],extra=cheeks)
ball((0,-192,-31),(38,39,33),'nose',16,8)
ball((-5,-229,-25),(12,4,5),'tan',8,4)
for d in [-1,1]:
 ball((d*21,-221,-48),(6,4,5),'line',7,4)
 ball((d*192,-8,-37),(30,28,49),'nose',13,8)
 ball((d*201,-30,-36),(14,10,30),'line',9,5)
for d,side in [(-1,'.R'),(1,'.L')]:
 C=V((d*80,-156,11));Q=R('Z',d*22)
 def at(x,y,z):return C+Q@V((d*x*.91,y,z*.93))
 pivot('eye'+side,C,Z*46)
 ball(at(-3,-8,0),(44,38,46),'brow',18,8,Q)
 ball(at(-4,-13,-1),(42,39,44),'white',22,12,Q)
 pivot('iris'+side,C,Z*26)
 prev=[]
 for rr in [0,.43,.75,1]:
  row=[]
  for j in range(18):
   a=j*tau/18;u=rr*cos(a);v=rr*sin(a);x=u*25-12*d;z=v*26+7
   row.append((vert(C+Q@V((x-3.64*d,-54+39*(1-sqrt(max(.01,1-(x/42)**2-(z/44)**2))),z-.93))),(.5+.5*u,.5+.5*v)))
   if rr==0:break
  if prev:
   for j in range(18):
    ix=dict([prev[(j-1)%len(prev)],row[j-1],row[j],prev[j%len(prev)]])
    face(list(ix),'iris',list(ix.values()))
  prev=row
 pivot('brow'+side,at(0,0,76),Z*29)
 h=-d*10-6
 tube([at(-45,-12,64+h),at(-34,-10,75+h),at(-3,-14,81+h),at(26,-11,77+h),at(47,-3,61+h)],[3,9,13,11,1],'brow',10,Y)
bn='head'
