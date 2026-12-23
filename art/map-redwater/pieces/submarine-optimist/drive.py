"""Drives the coast's test car over the submarine, on level sand: python drive.py          needs work/hull.npz from check.py, numpy and numba

From both sides, at an angle and lengthways both ways, at 36 to 94 km/h. Only the tower may stop it."""
import sys,os,numba,numpy as np
from math import *
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(HERE,'../../../map-coast/source'));import roam
w=roam.load(os.path.join(HERE,'work/hull.npz'));r=np.random.default_rng(1);bad=0
for v in (10,16.7,21,26):
 row=[]
 for name,turn in (('from the sides',90),('at 45 degrees',45),('lengthways',0)):
  S=[]
  for k in range(1000):a=radians(turn+r.uniform(-12,12)+180*(k%2));x,y=(r.uniform(-14,14),0) if turn else (0,r.uniform(-5,5));S.append((x-26*cos(a),y-26*sin(a),a))
  o=roam.batch(*roam.args(w),np.array(S),float(v),26*2.2/v+1,w['soft'],w['water']);stop=o[:,0]==2;tower=stop&(o[:,6]==1);hull=int((stop&~tower).sum());bad+=hull;row.append('%s: %d stopped by the hull, %d by the tower, longest jump %.0f m'%(name,hull,tower.sum(),o[:,7].max()))
 print('%2.0f km/h'%(v*3.6),' | '.join(row))
sys.exit('The hull stops cars' if bad else 0)
