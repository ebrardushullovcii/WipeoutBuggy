# Several scripts in one Blender process, so a busy machine is only queued for once: batch.py "package.py sharknado" "film.py sharknado" ...
import sys,os,traceback
D_B=os.path.dirname(os.path.abspath(__file__));JOBS=sys.argv[sys.argv.index('--')+1:];BAD=0
for j in JOBS:
 w=j.split();ENV=[a for a in w if '=' in a and a.split('=')[0].isupper()];w=[a for a in w if a not in ENV];old=dict(os.environ);os.environ.update(a.split('=',1) for a in ENV);sys.argv=['blender','--']+w[1:];f=D_B+'/'+w[0];print('OUT ==',j,flush=True)
 try:exec(compile(open(f,encoding='utf8').read(),f,'exec'),{'__name__':'__main__','__file__':f})
 except SystemExit as e:
  if e.code:BAD=1;print('OUT stopped',e.code)
 except BaseException:BAD=1;print('Error in',j);[print('OUT ',l) for l in traceback.format_exc().strip().split('\n')[-6:]]
 os.environ.clear();os.environ.update(old)
sys.exit(BAD)
