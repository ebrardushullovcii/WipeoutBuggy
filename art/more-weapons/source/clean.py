# Makes the .blend files fit for a public repository: picture paths become relative, no folder of the machine that built them stays inside.
# clean.py [names], all of them without names. Prints what it still finds, which has to be nothing
import bpy,os,sys,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];HOME=os.path.expanduser('~')
OUT='C:/blend-out' if os.name=='nt' else '/tmp/blend-out';os.makedirs(OUT,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
W=[s for h in {HOME,HOME.replace('\\','/')} for s in(h.encode(),)]
for n in A or sorted(f[:-6] for f in os.listdir(R) if f.endswith('.blend')):
 src=R+'/%s.blend'%n;t=OUT+'/%s.blend'%n;bpy.ops.wm.open_mainfile(filepath=src)
 for i in bpy.data.images:
  if i.source=='FILE':
   assert i.packed_file,i.name
   i.filepath_raw='//source/maps/'+os.path.basename(i.filepath_raw.replace('\\','/'));[setattr(p,'filepath',i.filepath_raw) for p in i.packed_files]
 for s in bpy.data.scenes:s.render.filepath='//'
 bpy.ops.wm.save_as_mainfile(filepath=t,compress=False);d=open(t,'rb').read()
 for w in W:d=d.replace(w,b'/'+bytes(len(w)-1))     # what is left is the folder of a file dialog. Same length, so the file stays valid
 open(t,'wb').write(d);bpy.ops.wm.open_mainfile(filepath=t);left=[w for w in W if w in d];k=(len(bpy.data.objects),len(bpy.data.actions),sum(len(m.vertices) for m in bpy.data.meshes))
 bpy.ops.wm.save_as_mainfile(filepath=t,compress=True);bpy.ops.wm.open_mainfile(filepath=t);assert k==(len(bpy.data.objects),len(bpy.data.actions),sum(len(m.vertices) for m in bpy.data.meshes)),n
 bpy.ops.wm.save_as_mainfile(filepath=OUT+'/check.blend',compress=False);e=open(OUT+'/check.blend','rb').read();left+=[w for w in W if w in e];shutil.copyfile(t,src);print('RESULT clean',n,k,'LEFT' if left else 'ok',left)
