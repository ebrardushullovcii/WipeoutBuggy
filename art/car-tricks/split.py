"""Short edges, so that a model can follow bumpy ground: the game lifts every point by the height of the ground below it."""
def split(b,most=.75,rounds=6):
 """Cuts every edge of a Batch that is longer than `most`, always in its middle, so neighbours still meet."""
 tri=[(tuple(f[k] for k in t),tuple(c[k] for k in t),s) for f,c,s in zip(b.f,b.c,b.sm) for t in [(0,i,i+1) for i in range(1,len(f)-1)]];mid={}
 for _ in range(rounds):
  out=[];more=False
  for f,c,s in tri:
   L=[(b.v[f[i]]-b.v[f[(i+1)%3]]).length for i in range(3)];i=max(range(3),key=L.__getitem__)
   if L[i]<=most:out.append((f,c,s));continue
   more=True;a,d,e=f[i],f[(i+1)%3],f[(i+2)%3];k=(min(a,d),max(a,d))
   if k not in mid:mid[k]=len(b.v);b.v.append((b.v[a]+b.v[d])/2)
   m=mid[k];ca,cd,ce=c[i],c[(i+1)%3],c[(i+2)%3];cm=(ca+cd)/2;out+=[((a,m,e),(ca,cm,ce),s),((m,d,e),(cm,cd,ce),s)]
  tri=out
  if not more:break
 b.f,b.c,b.sm=[list(t[0]) for t in tri],[list(t[1]) for t in tri],[t[2] for t in tri];return b
