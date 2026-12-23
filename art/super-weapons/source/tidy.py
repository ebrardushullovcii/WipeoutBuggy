# Saves .blend files without private folder paths, so they can be public. Used by package.py and surfers_super.py.
# On its own: tidy.py name [name ...] cleans existing files
import bpy,os,sys,shutil
def tidy_save(path):
 """Packed pictures keep only a relative path. The file is written in a neutral place first, because Blender stores where it was saved"""
 for i in bpy.data.images:
  if i.source=='FILE' and (i.filepath_raw or i.packed_files):
   n=os.path.basename(i.filepath_raw.replace('\\','/')) or i.name+'.png';i.filepath_raw='//source/maps/'+n
   for p in i.packed_files:p.filepath='//source/maps/'+n
  if '/' in i.name or '\\' in i.name:i.name=i.name.replace('\\','/').split('/')[-1]
 for s in bpy.data.scenes:s.render.filepath='//'
 for t in list(bpy.data.texts):t.filepath=''
 for w in bpy.data.window_managers:
  for v in w.windows:
   for a in v.screen.areas:
    for q in a.spaces:
     if q.type=='FILE_BROWSER' and q.params:q.params.directory=b'//'
 t=os.path.join(os.environ.get('PUBLIC','/tmp'),os.path.basename(path));bpy.ops.wm.save_as_mainfile(filepath=t,compress=True,relative_remap=False,copy=True);shutil.move(t,path)
if __name__=='__main__' and sys.argv[1:] and __file__.endswith('tidy.py'):
 R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
 for n in [a for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]) if a!='--']:bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%n,load_ui=False);tidy_save(R+'/%s.blend'%n);print('OUT tidy',n,flush=True)
