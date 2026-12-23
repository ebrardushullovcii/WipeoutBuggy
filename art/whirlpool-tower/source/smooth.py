"""Do the moves jump anywhere, and do the loops close? python3 smooth.py"""
import json
from math import *
M=json.load(open('../moves.json'));bad=0
def ang(p,q):
 k=1 if sum(a*b for a,b in zip(p,q))>0 else -1;return degrees(4*asin(min(1,sqrt(sum((a-k*b)**2 for a,b in zip(p,q)))/2)))
for c,v in M['clips'].items():
 W=[]
 for n,e in v['parts'].items():
  r,l=e['rot'],e['loc']
  a=[ang(x,y) for x,y in zip(r,r[1:])]
  if a:i=a.index(max(a));W.append((round(a[i]),n,round(i/M['fps'],2)))
  if v['loop'] and len(r)>1 and ang(r[0],r[-1])>1.5 or v['loop'] and len(l)>1 and dist(l[0],l[-1])>.05:bad+=1;print('LOOP OPEN',c,n,round(ang(r[0],r[-1]),1),round(dist(l[0],l[-1]),2))
 W.sort(reverse=True);bad+=W[0][0]>120;print(f'{c:12} fastest per step of 1/15 s:',W[:3])
chain=[('KnockedOut',-1,'Revive',0),('Revive',-1,'Idle',0),('Flush',-1,'Dab',0),('Dab',-1,'Idle',0),('Burp',-1,'Idle',0),('Gulp',-1,'Swallow',0),('RoyalFlush',-1,'Idle',0),('Offended',-1,'Idle',0)]
for a,i,b,j in chain:
 g=max((ang(M['clips'][a]['parts'][n]['rot'][i],M['clips'][b]['parts'][n]['rot'][j]),n) for n in M['clips'][a]['parts'] if n in M['clips'][b]['parts']);print(f'{a} -> {b}: biggest step {g[0]:.0f} degrees ({g[1]})')
print('SMOOTH' if not bad else 'PROBLEMS')
