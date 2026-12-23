"""Free driving on Redwater and on the coast with the coast's test car: how far between stops, how much air.
python source/roll.py speed_mps name=collision.npz ...   Every map gets 4,000 random open spots and headings."""
import sys,json;sys.path[:0]=['../map-coast/source'];import numpy as np,roam
v=float(sys.argv[1])
for a in sys.argv[2:]:
 name,path=a.split('=');w=roam.load(path);r=np.random.default_rng(5);G=w['G'];gy,gx=np.gradient(G,.5);n=60000;S=np.c_[r.uniform(w['ax'][0]+25,w['ax'][-1]-25,n),r.uniform(w['ay'][0]+25,w['ay'][-1]-25,n),r.uniform(0,2*np.pi,n)]
 i=np.round((S[:,0]-w['lo'][0])*2).astype(int);j=np.round((S[:,1]-w['lo'][1])*2).astype(int);S=S[(G[j,i]>w['water']+.3)&(np.hypot(gx[j,i],gy[j,i])<.45)];S=S[roam.clear(*roam.args(w),S)][:4000]
 o,q=roam.report(name,w,S,v);air=q[:,2];d=q[:,1];o={k:o[k] for k in('map','kmh','drives','stopped_pct','metres_between_stops','clean_200m_pct','air_pct','jumps_over_12m_per_km','what')};o['one_jump_every_m']=round(float(d.sum()/max(1,q[:,9].sum())));o['longest_jump_middle_m']=round(float(np.median(q[:,7])),1);print(json.dumps(o,ensure_ascii=False));np.save('work/roll-%s.npy'%name,q)
