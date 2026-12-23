offset=H*Z-4*Y;bn='head';group='Portrait'
def pivot(key,p,axis,parent='head'):
 global bn
 bn=key;bind[key]=(V(p)+offset,V(p)+offset+axis,parent)
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:v.y+=-18*exp(-((x-129)/39)**2-((z+48)/32)**2)+4*exp(-((x-91)/12)**2-((z+78)/18)**2)
 return v
body(profile,'face',48,vs=[(r[0]+177)/362 for r in profile],extra=cheeks)
ball((0,-192,-31),(38,39,33),'skin',16,8)
ball((-5,-229,-25),(11,4,5),'blush',8,4)
for d in [-1,1]:
 ball((d*21,-221,-48),(6,4,5),'line',7,4)
 ball((d*192,-8,-37),(31,28,52),'skin',14,8)
 ball((d*201,-30,-36),(14,10,30),'blush',9,5)
for d,side in [(-1,'.R'),(1,'.L')]:
 C=V((d*79,-157,14));Q=R('Z',d*22)
 def at(x,y,z):return C+Q@V((d*x*.91,y,z*.93))
 pivot('eye'+side,C,Z*46)
 ball(at(-3,-8,0),(49,39,52),'brow',18,8,Q)
 ball(at(-4,-17,-1),(45.5,41,48.5),'white',24,14,Q)
 pivot('iris'+side,C,Z*26)
 prev=[]
 for rr in [0,.43,.75,1]:
  row=[]
  for j in range(18):
   a=j*tau/18;u=rr*cos(a);v=rr*sin(a);x=u*25-7*d;z=v*26+3
   row.append((vert(C+Q@V((x-3.64*d,-60+41*(1-sqrt(max(.01,1-(x/45.5)**2-(z/48.5)**2))),z-.93))),(.5+.5*u,.5+.5*v)))
   if rr==0:break
  if prev:
   for j in range(18):
    ix=dict([prev[(j-1)%len(prev)],row[j-1],row[j],prev[j%len(prev)]])
    face(list(ix),'iris',list(ix.values()))
  prev=row
 pivot('brow'+side,at(0,0,80),Z*29)
 # one eyebrow has a question
 h=19 if d>0 else -2;q=1 if d>0 else 0
 tube([at(-46,-12,66+h+9*(1-q)),at(-32,-11,76+h+6*(1-q)),at(-3,-15,82+h+7*q),at(26,-12,75+h+4*q),at(49,-2,57+h-3*q)],[3,9,12.5,10,1],'brow',10,Y)
bn='head'
