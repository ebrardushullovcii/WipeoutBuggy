"""Every weapon in every place on the shopping cart, through all its moves, against the cart, its wheels, the ten drivers and each other. Then every possible set of six.
Works on small cubes of 4 cm. Reads the sweeps in more-weapons/work and super-weapons/work and the drivers in monster-truck/work. Writes ../../cart-places.json. python cart_places.py"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pv import *; import roof,json,itertools,time,pickle
T0=time.time(); G=.04; OFF=np.array((-4.2,-4.6,-.6)); DIM=(210,230,150)
def vox(P): q=np.floor((P-OFF)/G).astype(int); ok=((q>=0)&(q<DIM)).all(1); q=q[ok]; return np.unique(q[:,0]*DIM[1]*DIM[2]+q[:,1]*DIM[2]+q[:,2])
def dense(t):
    e=np.linalg.norm(t-t[:,[1,2,0]],axis=2).max(1); out=[]
    for lo,hi,k in((0,.05,2),(.05,.15,5),(.15,.5,15),(.5,99,50)):
        p=t[(e>lo)&(e<=hi)]
        if len(p): out+=[(p[:,0]*(k-i-j)+p[:,1]*i+p[:,2]*j)/k for i in range(k+1) for j in range(k+1-i)]
    return np.concatenate(out)
src=open(SRC+'/cart.py').read(); i=src.index("    with bpy.data.libraries.load"); j=src.index("    for n, sx, sy in"); ns=dict(__file__=SRC+'/cart.py',__name__='c'); exec(src[:i]+src[j:],ns); f=ns['cart'](); rk=ns['racks'](); C=np.array(list(ns['C'])); R_=ns['RACKS']
car=[]; wheels=[]
for n,p in f.parts.items():
    t,_,_=tri([p['ob']])
    if n.startswith(('Wheel','Fork')):
        w='Wheel_'+n[-2:]; c=f.parts['Fork_'+n[-2:]]['at']
        for st in ((-25,0,25) if n[-2]=='F' else (-12,0,12)):
            for up in (-.10,0,.12): a=base.turn(0,0,radians(st)); wheels.append(dense((t-c)@a.T+c+np.array((0,0,up))))
    else: car.append((n,dense(t)))
deck=glb(ART+'/hero-buggy/buggy.glb',lambda n:'deck' in n.lower())[0]+C; car.append(('Cockpit',dense(deck)))
D=[np.array([tuple(q) for q in v])+C for v,_ in pickle.load(open(ART+'/monster-truck/work/drivers.pickle','rb')).values()]
CAR={n:vox(p) for n,p in car}; CAR['Wheels']=vox(np.concatenate(wheels)); CAR['Drivers']=vox(np.concatenate(D)); RK={n:vox(dense(tri([p['ob']])[0])) for n,p in rk.parts.items()}
for n,v in RK.items(): print(n,'touches',{k:len(np.intersect1d(v,c)) for k,c in CAR.items() if len(np.intersect1d(v,c))})
RT,FR,RE,RI=R_['Roof'],R_['Front'],R_['Rear'],R_['Rim']
def P(at,turn,name,rack=()): return dict(at=at,turn=turn,name=name,rack=rack)
RF=('Rack_Roof',)
roof_=lambda a=0:[P((0,-.42,RT),a,'Pallet, front',RF),P((0,.84,RT),a,'Pallet, back',RF),P((0,.20,RT),a,'Pallet, middle',RF),P((.52,-.45,RT),a,'Pallet, front left',RF),P((-.52,-.45,RT),a,'Pallet, front right',RF),P((.52,.84,RT),a,'Pallet, back left',RF),P((-.52,.84,RT),a,'Pallet, back right',RF)]
front=lambda a=0:[P((.50,-2.88,FR),a,'Front crate, left',('Rack_Front_L',)),P((-.50,-2.88,FR),a,'Front crate, right',('Rack_Front_R',))]
rear=lambda a=0:[P((.50,2.92,RE),a,'Rear crate, left',('Rack_Rear_L',)),P((-.50,2.92,RE),a,'Rear crate, right',('Rack_Rear_R',))]
rim=lambda a=0:[P((1.09,1.22,RI),a,'Rim crate, left',('Rack_Rim_L',)),P((-1.09,1.22,RI),a,'Rim crate, right',('Rack_Rim_R',))]
seat=lambda dy=0,a=0,z=.93:[P((.33,C[1]+.04+dy,C[2]+z),a,'Passenger seat')]
pipe=lambda:[P((x*.45,y,z),0,n_) for y in (2.44,2.52,2.60) for z in (.84,) for x,n_ in ((-1,'Right nozzle'),(1,'Left nozzle'))]
gen=lambda a=0:rim(a)+roof_(a)+front(a)+rear(a)
PL={'Rex':rear(180)+rim(180)+roof_(180)+front(180),'WaveTaps':[P((x,y,z),0,'Both sides of the frame') for x in (1.32,1.40,1.48) for y in (0,-.1,.1) for z in (.72,.80,.62)],'ChumBucket':[P((0,y,z),180,'Tow hitch') for y in (2.2,2.4,2.6) for z in (.40,.34,.30)],'BeachBlaster':roof_()+front(),'Catcher':roof_()+rim(),'PinballMachine':[P((0,.14,RT+.12),0,'Whole pallet',RF),P((0,.30,RT+.12),0,'Whole pallet',RF)],
 'Mortar':rim()+rear()+front()+roof_(),'RexMortar':rim(180)+rear(180)+front(180)+roof_(180),'DuckDispenser':rim()[::-1]+rear()[::-1]+front()[::-1]+roof_(),'BathTub':rim(180)[::-1]+rear(180)[::-1]+front(180)[::-1]+roof_(180),'Washer':seat(0,180,.96)+roof_()+front()+rear(),'SharkWasher':roof_()+front()+rear(),'Tuba':front(0)[::-1]+rim(180)[::-1]+roof_(180)+rear(180),'WhaleSignal':front()+rim()+rear()+roof_(),
 'Speakers':roof_()+front()+rear()+rim(),'Podium':roof_(180)+rim(180)+front(180)+rear(180),'Octopus':roof_(180)+rim(180)+front(180)+rear(180),'Flamingo':roof_(180)+rim(180)+rear(180)+front(180),'Kennel':seat(0,180,.96)+front()+rear()+rim()+roof_(),'Arcade':seat(0,0,.93)+front()+rear()+rim()+roof_(),'Tub':front(180)+rear()+rim()+roof_(),'FryBox':front(180)+rear()+rim()+roof_(),'Toolbox':seat(-.06,-90,.96)+front(180)+rear()+rim()+roof_(),
 'HotSauce':pipe(),'SauceDancer':pipe(),'Snowman':pipe()[::-1],'SawFish':[P((0,0,0),0,'All four hubs')],'Ant_L':[P((.62,y,z),0,'Both torches') for y in (-2.40,-2.48) for z in (1.72,1.80)],'TsunamiFlippers':[P((x,y,z),0,'Both sides of the frame') for x in (.15,.25,.35,.45) for z in (.30,.45,.60) for y in (0,-.14)]}
OTHER=lambda L:[dict(q,turn=(q['turn']+180)%360) for q in L if q['rack'] and q['rack'][0]!='Rack_Roof']
for n in PL:
    if any(q['rack'] and q['rack'][0]!='Rack_Roof' for q in PL[n]) or n in('Catcher','BeachBlaster','Tuba','Flamingo','RexMortar'): PL[n]=PL[n]+OTHER(PL[n])
PL['Catcher']+=front()+rear()+rear(180); PL['BeachBlaster']+=rear()+rim()
for n in PL:
    if any(q['rack']==RF for q in PL[n]) and n!='PinballMachine': PL[n]=PL[n]+[P((x,2.06,RT),t,'Back pallet, '+w,('Rack_Back',)) for t in (0,180) for x,w in ((.50,'left'),(-.50,'right'))]
BASE={}
def pts(n):
    if n not in BASE:
        p=roof.sweep(n)
        if n=='SawFish':
            one=p[(p[:,0]>0)&(p[:,1]<0)]-np.array((1.19,-1.045,.493)); xs=np.linspace(-.02,1.79,46); rr=np.hypot(one[:,1],one[:,2]); q=[]
            for a,b in zip(xs,xs[1:]):
                k=(one[:,0]>=a)&(one[:,0]<=b); r=rr[k].max() if k.any() else .02
                for h in np.arange(0,r+.001,.035): m=max(6,int(tau*h/.035)); th=np.arange(m)*tau/m; q.append(np.stack([np.full(m,(a+b)/2),h*np.cos(th),h*np.sin(th)],1))
            one=np.concatenate(q); out=[]
            for sx in(1,-1):
                for sy in(1,-1):
                    for st in(-25,0,25):
                        for up in(-.10,0,.12): a=base.turn(0,0,radians(st)); w=(one+np.array((.13,0,0)))*np.array((sx,1,1)); out.append(w@a.T+np.array((sx*ns['WX'],sy*ns['AY'],ns['WR']+up)))
            p=np.concatenate(out)
        BASE[n]=p
    p=BASE[n]; return p
def at(n,q):
    p=pts(n)
    if n=='WaveTaps': p=p.copy(); k=p[:,0]<-1.1; p[k,0]+=2.24-2*q['at'][0]
    if n=='TsunamiFlippers': p=p+np.where(p[:,:1]>0,1,-1)*np.array((q['at'][0],0,0)); q=dict(q,at=(0,*q['at'][1:]))
    a=radians(q['turn']); c,s=cos(a),sin(a); o=np.stack([p[:,0]*c-p[:,1]*s,p[:,0]*s+p[:,1]*c,p[:,2]],1)+np.array(q['at'])
    if n=='Ant_L': o=np.concatenate([o,o*np.array((-1,1,1))])
    return o
V={}; OK={}
for n,L in PL.items():
    good=[]; bad={}
    for i,q in enumerate(L):
        p=at(n,q); own=p[p[:,2]>q['at'][2]+.045] if q['rack'] or 'seat' in q['name'] else p; v=vox(own); hit={k:len(np.intersect1d(v,c)) for k,c in CAR.items()}; hit={k:x for k,x in hit.items() if x}
        if n in('HotSauce','SauceDancer','Snowman'): hit.pop('Engine',0)
        if n=='SawFish': hit.pop('Wheels',0)
        if 'seat' in q['name']: hit.pop('Cockpit',0)
        if n=='Ant_L': hit.pop('Face',0)
        if n in('WaveTaps','TsunamiFlippers','ChumBucket'): hit={k:x for k,x in hit.items() if x>6}
        if not hit: k='%s %d'%(n,len(good)+1); V[k]=np.unique(np.concatenate([v]+[RK[r] for r in q['rack']])) ; good.append(dict(q,racks=set(q['rack']),own=v)); 
        else: bad.setdefault(q['name'],hit)
    OK[n]=good; print('%-16s %d of %d'%(n,len(good),len(L)), [g['name'] for g in good][:4], '| BAD', dict(list(bad.items())[:4]))
print(round(time.time()-T0),'s')

# ---- which places get in each other's way, and is there an answer for every set of six?
import re as _re
_s=open(ART+'/monster-truck/source/spots.py').read(); _n={}; exec(_s[_s.index('REPLACES = '):].split('\n')[0],_n); REP=_n['REPLACES']; print(REP)
names=list(OK); keys=[(n,i) for n in names for i in range(len(OK[n]))]; K={k:i for i,k in enumerate(keys)}; own=[OK[n][i]['own'] for n,i in keys]; rack=[OK[n][i]['racks'] for n,i in keys]; full=[np.unique(np.concatenate([own[a]]+[RK[r] for r in rack[a]])) for a in range(len(keys))]
box=[(v.min(),v.max()) for v in own]; clash=np.zeros((len(keys),)*2,bool)
def un(v): z=v%DIM[2]; y=v//DIM[2]%DIM[1]; x=v//(DIM[1]*DIM[2]); return np.array([[x.min(),y.min(),z.min()],[x.max(),y.max(),z.max()]])
BB=[un(v) for v in full]
for a in range(len(keys)):
    for b in range(a):
        if keys[a][0]==keys[b][0]: continue
        if (BB[a][0]>BB[b][1]).any() or (BB[b][0]>BB[a][1]).any(): continue
        # a rack both stand on does not count
        sa,sb=rack[a]-rack[b],rack[b]-rack[a]; A=np.concatenate([own[a]]+[RK[r] for r in sa]) if sa else own[a]; B=np.concatenate([own[b]]+[RK[r] for r in sb]) if sb else own[b]
        same=[OK[keys[c][0]][keys[c][1]] for c in (a,b)]; crate=[r for r in rack[a]&rack[b] if r not in ('Rack_Roof','Rack_Back')]
        if crate or len(np.intersect1d(own[a],B)) or (sa and len(np.intersect1d(A,own[b]))): clash[a,b]=clash[b,a]=True
print('clashes',int(clash.sum()/2),'of',len(keys),'places',round(time.time()-T0),'s')
mask=[sum(1<<int(j) for j in np.nonzero(clash[a])[0]) for a in range(len(keys))]; idx={n:[K[n,i] for i in range(len(OK[n]))] for n in names}
def solve(S):
    S=sorted(S,key=lambda n:len(idx[n])); 
    def go(d,bad,out):
        if d==len(S): return out
        for a in idx[S[d]]:
            if not bad>>a&1:
                q=go(d+1,bad|mask[a],out+[a])
                if q: return q
    return go(0,0,[])
FAIL=[]; never=0; tot=0; from collections import Counter; W=Counter(); TOGETHER={('SawFish',)}
for S in itertools.combinations(names,6):
    if any(q in S for n in S for q in REP.get(n,())): continue
    tot+=1
    if not solve(S): never+=1; W.update(S); FAIL.append(S)
print('sets',tot,'without an answer',never,W.most_common(8),round(time.time()-T0),'s'); pairs=[p for p in itertools.combinations(names,2) if not any(q in p for n in p for q in REP.get(n,())) and not solve(p)]; tri_=Counter(t for S in FAIL[:4000] for t in itertools.combinations([n for n in S if n!='PinballMachine'],2)); print('pairs that never fit',pairs,'often together',tri_.most_common(8))
out={}
wp=json.load(open(ART+'/monster-truck/places.json'))['parts']
for n in names:
    out[n]=dict(replaces=list(REP.get(n,())),places=[dict(name=g['name'],at=[round(float(x),3) for x in g['at']],turn_z=g['turn'],needs=sorted(g['racks']),blocked_by=['%s %d'%(keys[b][0],keys[b][1]+1) for b in np.nonzero(clash[K[n,i]])[0]]) for i,g in enumerate(OK[n])])
json.dump(dict(note='Cart space, Blender axes, metres and degrees about Z, +X is the left side. Give each part its first place that nothing blocks. If a new part finds no place, move the others. needs: these racks have to be switched on.',parts=out),open(os.path.dirname(SRC)+'/cart-places.json','w'),indent=1)
