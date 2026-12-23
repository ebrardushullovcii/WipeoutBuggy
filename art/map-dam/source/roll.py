"""Free driving over the dam with the coast's test car: how often it stops, how far between stops, how often it jumps.
python source/roll.py speed_mps stage [collision.npz]   4,000 random open, dry spots and headings. Stage 1 is the full lake, 5 the empty one."""
import sys,json;sys.path[:0]=['../map-coast/source'];import numpy as np,roam
v=float(sys.argv[1]);k=int(sys.argv[2]);path=sys.argv[3] if len(sys.argv)>3 else 'work/collision.npz';plan=json.load(open('work/map.json'))
w=roam.load(path);w['water']=plan['levels'][k-1];r=np.random.default_rng(5);G=w['G'];gy,gx=np.gradient(G,.5);n=60000
S=np.c_[r.uniform(w['ax'][0]+25,w['ax'][-1]-25,n),r.uniform(w['ay'][0]+25,w['ay'][-1]-25,n),r.uniform(0,2*np.pi,n)]
i=np.round((S[:,0]-w['lo'][0])*2).astype(int);j=np.round((S[:,1]-w['lo'][1])*2).astype(int);S=S[(G[j,i]>w['water']+.3)&(np.hypot(gx[j,i],gy[j,i])<.45)];S=S[roam.clear(*roam.args(w),S)][:4000];assert len(S)==4000
o,q=roam.report('stage %d'%k,w,S,v);d=q[:,1];o={a:o[a] for a in('map','kmh','drives','stopped_pct','metres_between_stops','clean_200m_pct','air_pct','what')}
o['one_jump_every_m']=round(float(d.sum()/max(1,q[:,9].sum())));o['into_the_lake_pct']=round(100*float((q[:,0]==1).mean()),1);o['off_the_edge_pct']=round(100*float((q[:,0]==3).mean()),1);o['longest_jump_middle_m']=round(float(np.median(q[:,7])),1)
print(json.dumps(o,ensure_ascii=False));np.save('work/roll-%d-%d.npy'%(k,round(v)),np.c_[S,q])
