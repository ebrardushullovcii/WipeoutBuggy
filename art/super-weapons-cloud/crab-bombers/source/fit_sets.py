# Does every set of six weapons with the crab airport among them still fit on the car? Runs the place solver of more-weapons with it added,
# and with the super weapons that are not in the shared list yet. Writes only into work/sweeps
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));A_=os.path.normpath(os.path.join(D_,'..','..','..'));MW_=A_+'/more-weapons/source';SW_=A_+'/super-weapons/source';__file__=os.path.join(MW_,'places.py');t=open(__file__,encoding='utf8').read();sys.dont_write_bytecode=True;sys.path.insert(0,MW_);sys.argv=['x','--']
i=t.index("exec(open(os.path.dirname");k=t.index("from mathutils.bvhtree");t=t[:i]+"exec(open(MW_+'/kit.py').read());ROOT=os.path.dirname(D_)\n"+t[k:]
s_=open(SW_+'/sets.py',encoding='utf8').read();exec(s_[s_.index('NEW={'):s_.index('a="exec')])
NEW['MumPhone']=(dict(weapon='Alien abduction',root='MumPhone',step=2,spots=[((0,2.37,.50),0,'Rear bumper'),((-1.45,-.02,.42),90,'Right running board'),((0,-2.30,.60),180,'Front bumper')],replaces=('Arcade','Tub')),'super-weapons-cloud/alien-abduction/alien-abduction.blend')
NEW['MusicBlender']=(dict(weapon='Flamingo blender',root='MusicBlender',step=2,spots=[((0,.28,2.18),180,'Roof, middle'),((0,-1.02,1.045),180,'Hood, middle'),((0,1.62,1.505),180,'Rear wing, middle'),((0,2.38,.50),180,'Rear bumper'),((1.04,1.06,1.31),180,'Left rear fender')],replaces=('Flamingo','SawFish')),'super-weapons-cloud/flamingo-blender/flamingo-blender.blend')
NEW={n:v for n,v in NEW.items() if os.path.exists(A_+'/'+v[1])}
NEW['CrabTower']=(dict(weapon='Crab bombers',root='CrabTower',step=2,spots=[((0,2.42,.50),0,'Rear bumper'),((0,1.62,1.505),0,'Rear wing, middle'),((0,-2.30,.60),180,'Front bumper'),((1.50,-.02,.42),-90,'Left running board'),((0,-1.07,1.045),180,'Hood, middle')],replaces=('FryBox','Toolbox')),'super-weapons-cloud/crab-bombers/crab-bombers.blend')
a="exec(open(SRC+'/place_list.py').read())"
if a not in t:raise SystemExit('places.py has changed')
t=t.replace(a,a+"\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES[f_]=[n_]\n").replace('ART=os.path.dirname(ROOT)','ART=A_').replace("print('RESULT","print('OUT")
# every pair of places on all cores: the parts are forked, so nothing is loaded twice.
# Every 60th triangle is tried first: two parts in one place touch a million times, and one touch is enough
a=t[t.index("for a,b in itertools.combinations(K,2):"):t.index("for k in K:")]
t=t.replace(a,"import multiprocessing as mp_\nQ_=[(a,b) for a,b in itertools.combinations(K,2) if a[0]!=b[0]];THIN={k:place(SHAPE[k[0]][0],SHAPE[k[0]][1][::60],PARTS[k[0]]['spots'][k[1]]) for k in K};hq_=lambda i:bool(hit(THIN[Q_[i][0]],THIN[Q_[i][1]]) or hit(THIN[Q_[i][0]],NODE[Q_[i][1]]) or hit(NODE[Q_[i][0]],NODE[Q_[i][1]]))\nwith mp_.get_context('fork').Pool(os.cpu_count()) as p_:R_=p_.map(HQ_,range(len(Q_)),4)\nfor (a,b),h in zip(Q_,R_):\n if h:X_[a].add(b);X_[b].add(a)\nprint('OUT pairs tested %.0f s'%(time.time()-T0),flush=True)\n")
def HQ_(i):return hq_(i)
a='for s in itertools.combinations(names,min(6,len(names))):';assert a in t
t=t.replace(a,"for s in (tuple(sorted(q+('CrabTower',),key=names.index)) for q in itertools.combinations([n for n in names if n!='CrabTower'],5)):")   # only sets with the airport
exec(t[:t.index("json.dump({'note'")])
print('OUT sets with the airport',sets,'and without a place for everything',len(FAIL));[print('OUT  ',*s) for s in FAIL]
