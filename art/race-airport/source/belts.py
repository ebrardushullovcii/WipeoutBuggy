"""Do the belts leave the race drivable? The test car rides every belt at its own speed plus the belt's, with a shove halfway, and takes the jump that follows the first one
with all of that speed still on it, which is more than the game leaves. Also checks that data/race_belts.csv is what route.py says. Run source/verify.py first.
python source/belts.py   (writes belt-results.json)"""
import sys,json,csv;sys.path[:0]=['source'];import pack as P;from pack import *
KMH=((17.2,'new car'),(21.1,"today's car"),(26.4,'boost'))
def ride(j):
 k,v,who=j;name,b0,b1,u0,u1,sp=R.belts[k];g=np.random.default_rng(k*100+int(v));ok=[];bad=[]
 for n in range(60):
  a=np.arange(b0-20,b1+12,6.);u=g.uniform(u0+1.2,u1-1.2);shove=0. if n<20 else g.choice([-1,1])*g.uniform(1,3.5);s=u+shove*np.exp(-((a-(b0+b1)/2)/14)**2)
  p=xy(a,s);t=np.full((60*60,4),np.nan);r=roam.drive(*A,p[0,0],p[0,1],atan2(p[1,1]-p[0,1],p[1,0]-p[0,0]),v+sp,60.,t,p[1:].copy(),13.,-1.,above=float(P.p0z(p[0])));ok.append(r[0]==4)
  if r[0]!=4:bad.append(r)
 return dict(test='on the belt: '+name,who=who,kmh=round(v*3.6),kmh_over_ground=round((v+sp)*3.6),arrived=sum(ok),of=60,stopped=tally(bad))
def job(j):return ride(j[1:]) if j[0]=='ride' else dict(P.job(('jump',j[1]+5,0)),test='jump 1 with the check-in belt still on it',who=j[2])
if __name__=='__main__':
 rows=list(csv.DictReader(open('../../data/race_belts.csv',encoding='utf8')));rows=[r for r in rows if r['Track']=='FinalBoardingCall'];assert len(rows)==len(R.belts)
 for r,(n,b0,b1,u0,u1,v) in zip(rows,R.belts):
  assert r['DisplayName']==n and all(abs(float(r[k])-w)<.06 for k,w in (('FromM',b0),('ToM',b1),('SideM',(u0+u1)/2),('WidthM',u1-u0),('Speed',v))),(r,n)
  a=np.arange(b0,b1,1.);assert np.all(np.maximum(abs(u0),abs(u1))<=R.racing(a)+.01),n+' sticks out over the kerb'
 print('data/race_belts.csv fits route.py')
 job(('ride',0,17.2,''))
 with Pool(4) as p:out=p.map(job,[('ride',k,v,w) for k in range(4) for v,w in KMH]+[('jump',v,w) for v,w in KMH],1)
 for o in out:print(*['%s=%s'%k for k in o.items()])
 json.dump(out,open('belt-results.json','w'),indent=1,ensure_ascii=False,default=int)
