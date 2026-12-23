# Runs a tool of the other super weapons on this folder, so there is only one version of each:
#   python source/shared.py package.py crab-bombers       (or: blender -b --factory-startup -P source/shared.py -- package.py crab-bombers)
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));T_=os.path.join(D_,'..','..','..','super-weapons','source');A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
N=A[0];t=open(os.path.join(T_,N),encoding='utf8').read();os.makedirs(os.path.join(D_,'..','work'),exist_ok=True)
SWAP={'shot.py':(("AR=os.path.dirname(ROOT_)","AR=os.path.abspath(ROOT_+'/../..')"),("SS=ROOT_+'/surfer-super.blend'","SS=ROOT_+'/surfer-crab.blend'"),("ROOT_+'/surfer-dance.blend'","AR+'/super-weapons/surfer-dance.blend'")),
 'package.py':(("('eye','eyemad','dropit','walkies','news2')","('eye','five','go','wait','roundel','frybywire','tips','tower','pitcrew','splash')"),("os.path.join(ROOT,'source','tidy.py')","os.path.join(ART,'super-weapons','source','tidy.py')"),
  # what makes a gull a gull from far away stays: legs, goggles, ketchup, pupils
  ("if max(d)<dg and not art and","if max(d)<dg and not (n==2 and max(d)>.22 and o.name=='CrabBomber_Mesh' and SIGN(ob,g)) and not art and"),("def lighter(","def SIGN(ob,g):\n q=max(me_groups(ob,g[0].index),default=(0,''))[1];return q in('fry','feet','p_eye_L','p_eye_R')\ndef me_groups(ob,i):return [(a.weight,ob.vertex_groups[a.group].name) for a in ob.data.vertices[i].groups]\ndef lighter(")),
 'verify.py':(("'Appear',","'Appear','Snack',"),),
 'mount.py':(("ART=os.path.dirname(ROOT);D=bpy.data","D=bpy.data"),),
 'finish_icon.py':(("{'pinball':","{'crab-bombers':('seagull-swarm','crab-crew'),'pinball':"),("(R+'/../%s/icons/%s.png'","(R+'/../../%s/icons/%s.png'"))}
for a,b in SWAP.get(N,()):
 if a not in t:raise SystemExit('shared tool %s has changed: %s'%(N,a))
 t=t.replace(a,b)
sys.path.insert(0,D_);sys.argv=[N,'--']+A[1:] if N!='finish_icon.py' else [N]+A[1:]
exec(compile(t,N,'exec'),{'__name__':'__main__','__file__':os.path.join(D_,N)})
