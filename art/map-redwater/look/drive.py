"""How the harbour corner drives with everything in it: 3,000 random starts in and around it, against the bare layout.

  python look/drive.py work/collision-new.npz work/collision-look.npz"""
import sys;sys.path[:0]=['../map-coast/source'];import numpy as np,roam
M=[roam.load(f) for f in sys.argv[1:3]];r=np.random.default_rng(4);S=np.c_[r.uniform(26,128,9000),r.uniform(-205,-58,9000),r.uniform(0,2*np.pi,9000)]
for w in M:S=S[roam.clear(*roam.args(w),S)]
S=S[:3000]
for v in (16.7,21.):
 for f,w in zip(('bare layout','with the look'),M):
  o=roam.batch(*roam.args(w),S,v,8.,w['soft'],w['water']);stop=o[:,0]==2;top={}
  for i in o[stop,6]:n=w['names'][int(i)] if i>=0 else 'steep ground';top[n]=top.get(n,0)+1
  print('%2.0f km/h %-14s stopped %4.1f%%, %4.0f m between stops |'%(v*3.6,f,100*stop.mean(),o[:,1].sum()/max(1,stop.sum())),dict(sorted(top.items(),key=lambda q:-q[1])[:12]))
