# The Dance floor's moves on the shared 20-bone skeleton, for every look in the crowd. surfers_dance.py -> surfer-dance.blend + .glb
# With "breaker" behind it, the same two for the tower breaker, who has the same bones -> breaker-dance.blend + .glb
# Surfer_Copycat is the whole show in step with Bass_Drop: wiped out, thrown up by the drop, two flops, headspin, wiped out again. Surfer_Headspin is the spin on its own.
import os;D_=os.path.dirname(os.path.abspath(__file__));t_=open(D_+'/surfers_super.py',encoding='utf8').read();__file__=D_+'/surfers_super.py';BIG='breaker' in __import__('sys').argv;WHO,PRE=('breaker','Breaker') if BIG else ('surfer','Surfer')
if BIG:t_=t_.replace('/surfers/surfer.blend','/surfers/tower-breaker.blend').replace("startswith('Kip')","startswith('Knuckles')")
exec(t_[:t_.index("def both(f,ph=0)")])
import numpy as np
def flat(p):return {k:np.array(v,float) for k,v in p.items()}
def blend(a,b,t):return {k:a[k]*(1-t)+b[k]*t for k in a}
def P_(body,at=(0,0,-.35),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=None,fa=None,th=None,ca=None,foot=((52,0,0),(52,0,0))):return flat(dict(body=body,at=at,spine=spine,chest=chest,head=head,ua=ua,fa=fa,th=th,ca=ca,foot=foot))
def flop(w,k=1):
 # the worm of Surfer_Worm, k: how big
 q,r,u=k*s(w),k*s(w-1.3),k*s(w-2.5)
 return P_((88+23*r,0,0),(0,0,-.35),(-10-26*q,0,0),(-12-30*q,0,0),(-42-24*q,0,0),((-.80,-.62,.10+.35*q),(.80,-.62,.10+.35*q)),((-.30,-.78,.52-.30*q),(.30,-.78,.52-.30*q)),((-.20,.16-.66*r,-.95),(.20,.16-.66*r,-.95)),((-.12,.40-.72*u,-.92),(.12,.40-.72*u,-.92)))
def tired(t):
 # flat on his belly, arms and legs anywhere, breathing. Lifts his head to see what is coming
 b=s(tau*t/15);up=smoothstep(2,12,t);return P_((88,0,0),(0,0,-.35),(-3-2*b,0,0),(-4-3*b-8*up,0,0),(-14-36*up,10*(1-up),24*(1-up)),((-.95,-.22,.22),(.95,-.22,.22)),((-.55,-.25,.80),(.55,-.25,.80)),((-.42,.06,-.90),(.42,.06,-.90)),((-.40,.06,-.92),(.40,.06,-.92)))
def tossed(t):
 k=s(t*1.5);return P_((74+10*k,0,0),(0,0,-.35),(-26,0,0),(-24,0,0),(-30,0,10*k),((-.80,-.10,.62+.3*k),(.80,-.10,.62-.3*k)),((-.72,-.15,.75-.4*k),(.72,-.15,.75+.4*k)),((-.45,.50+.3*k,-.75),(.45,.50-.3*k,-.75)),((-.30,.75,-.35),(.30,.75,-.35)))
def headstand(w):
 # on his hair, arms out, legs in a wide split that swings like a propeller
 q,r=s(w),c(w);return P_((180,5*q,0),(0,0,-.35),(3*q,3*r,0),(0,0,0),(2,0,0),((-.94,-.16,.18+.10*q),(.94,-.16,.18-.10*q)),((-.86,-.34,.42+.10*q),(.86,-.34,.42-.10*q)),((-.88,-.24*r,-.46+.10*q),(.88,.24*r,-.46-.10*q)),((-.80,.36*r,-.48),(.80,-.36*r,-.48)),((38,0,0),(38,0,0)))
def kicked():return P_((132,0,0),(0,0,-.35),(-14,0,0),(-12,0,0),(-20,0,0),((-.72,-.55,.42),(.72,-.55,.42)),((-.45,-.60,.72),(.45,-.60,.72)),((-.30,.55,-.80),(.30,-.35,-.90)),((-.20,.80,-.45),(.20,.10,-1)))
def play(p,yaw=0,lift=0):
 p=dict(p);p['body']=p['body']+np.array((0,0,yaw));tp=lambda v:tuple(tuple(x) if hasattr(x,'__len__') else float(x) for x in v);pose(arm,**{k:tp(v) for k,v in p.items()})
 # the lowest point of his body touches the ground, plus the jump
 bpy.context.view_layer.update();e=kip.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();z=min((e.matrix_world@v.co).z for v in m.vertices);e.to_mesh_clear();q=arm.pose.bones['pelvis'];q.location=q.location+q.bone.matrix_local.to_3x3().transposed()@V((0,0,lift-z))
def copycat(f):
 t=f-1;w=tau*(t-32)/11.25;S_=smoothstep
 if t<15:p=tired(t)
 elif t<27:p=blend(tired(15),tossed(t),S_(15,18,t)) if t<20 else blend(tossed(t),flop(w,.8),S_(21,27,t))
 elif t<47:p=flop(w)
 elif t<53:p=blend(flop(w),kicked(),S_(46,51,t)) if t<50 else blend(blend(flop(w),kicked(),S_(46,51,t)),headstand(tau*t/12),S_(49,55,t))
 elif t<55:p=blend(kicked(),headstand(tau*t/12),S_(49,55,t))
 elif t<79:p=headstand(tau*t/12)
 else:p=blend(headstand(tau*t/12),tired(0 if t>85 else 0),S_(79,87.5,t))
 u=max(0,min(1,(t-15)/10));lift=1.25*4*u*(1-u)+.22*4*max(0,(t-25)/5)*max(0,1-(t-25)/5)*(25<t<30)+.35*max(0,s(pi*max(0,min(1,(t-47)/6))))+.22*max(0,s(pi*max(0,min(1,(t-79)/6))))
 k=max(0,min(1,(t-50)/33));play(p,-360*4*(k*k*(3-2*k)*.35+k*.65),lift)
def headspin(f):w=tau*(f-1)/12;play(headstand(w),-30*(f-1))
CLIPS={PRE+'_Copycat':(91,copycat),PRE+'_Headspin':(13,headspin)}
for n,(k,fn) in CLIPS.items():
 if arm.animation_data:
  for t in arm.animation_data.nla_tracks:t.mute=True
 S.frame_set(1);clip(arm,n,k,fn,1)
rest(arm)
# kip stays in the file as a guide to look at, the crowd brings its own six looks. Saved and exported like surfer-super
b_=t_[t_.index("for a in bpy.data.actions:a.use_fake_user=True"):].replace('surfer-super',WHO+'-dance').replace("'OUT saved surfers'","'OUT saved',WHO").replace('[arm]+ch','[arm,kip]');ch=[];S.frame_end=90;bpy.ops.outliner.orphans_purge(do_recursive=True);exec(b_)
