"""Materialize only the two original test inputs under work/, without switching branches."""
from pathlib import Path
import subprocess, sys

baseline='b47fac6134d9312aa97661bb49e80057fb0f695f'
stage=Path('work/before')
stage.mkdir(parents=True,exist_ok=True)
for local,path in [('race-coast.blend','race-coast.blend'),('route.py','source/route.py')]:
 target=stage/local
 ref=baseline+':race-coast/'+path
 if not target.exists():
  incoming=target.with_suffix('.tmp')
  with incoming.open('wb') as fh:
   subprocess.run(['git','show',ref],stdout=fh,check=True)
  incoming.rename(target)
 if subprocess.check_output(['git','hash-object',str(target)])!=subprocess.check_output(['git','rev-parse',ref]):
  raise ValueError(f'{target} differs from the original. Move it aside before recreating the test data.')
subprocess.run([sys.executable,'route.py'],cwd=stage,check=True)
