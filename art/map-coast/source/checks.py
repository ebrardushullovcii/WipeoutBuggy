"""The map's own checks in one Blender run, each into its own report under work."""
import sys,os,io,contextlib,runpy,traceback
for name,files in [('checks',['check']),('clearance',['inspect_scene','flight','audit']),('playcheck',['playcheck'])]:
 out=io.StringIO()
 with contextlib.redirect_stdout(out):
  for f in files:
   try:runpy.run_path('source/%s.py'%f)
   except Exception:print('FAILED',f);traceback.print_exc(file=out)
 open('work/%s.txt'%name,'w',encoding='utf8').write(out.getvalue());print(name,'FAILED' if 'FAILED' in out.getvalue() else 'ran',len(out.getvalue().splitlines()),'lines')
