"""Run the game's own race export on the finished file and check both: markers against race-coast, where they stand, colours, and that
every exported part comes back the same size. Writes work/collision-game.npz: exactly what the game makes solid. Run source/plane_code.py first.
python source/verify.py   (about 40 s)"""
import bpy,re,os,sys,json,logging,numpy as np
logging.disable(logging.INFO)
sys.path[:0]=['source']
from route import *
bad=[];HERE=os.getcwd()
def need(ok,what):
 if not ok:bad.append(what)
def marks(path):
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path));return {o.name:o for c in bpy.context.scene.collection.children if c.name[:2]=='10' for o in c.objects}
def plain(n):
 for w in ('Needle Pier','Flume Nine',*cut_names):n=n.replace(w,'<cut>')
 return re.sub(r'-?\d+','#',n)
coast={plain(n):sorted(k for k in o.keys()) for n,o in marks('../race-coast/race-coast.blend').items()}
own=marks('race-airport.blend');here={plain(n):sorted(k for k in o.keys()) for n,o in own.items()}
print('kinds of markers: coast',len(coast),'here',len(here),'| only on the coast:',sorted(set(coast)-set(here)),'| only here:',sorted(set(here)-set(coast)))
for k in set(coast)&set(here):need(set(coast[k])<=set(here[k]),'%s lacks %s'%(k,set(coast[k])-set(here[k])))
S=np.arange(-40,L+60,.5);lx,ly,lt=line(S);n=0
for name,o in own.items():
 p=o.matrix_world.translation;m=re.match('(CP|Line|Reset|Item|Grid|Plane|Belt)',name)
 if not m or 'main_m' in o:continue
 k=int(np.abs(S-o['station_m']).argmin());u=(p.x-lx[k])*sin(lt[k])-(p.y-ly[k])*cos(lt[k]);h=float(surface(S[k],u));n+=1;d=hypot(lx[k]-p.x,ly[k]-p.y)
 need(d<6 and -.1<p.z-h<1.15,'%s stands %.1f m off the line, %.1f m above it'%(name,d,p.z-h));f=o.matrix_world.to_3x3().col[1];need(f.x*cos(lt[k])+f.y*sin(lt[k])>.99,name+' points the wrong way')
 for lip,*_,gap in jumps:need(not(lip-20<o['station_m']<lip+gap+2),name+' stands in a jump')
for o in own.values():
 for key in ('target','trigger_target'):need(key not in o or o[key] in bpy.data.objects,'%s points to missing %s'%(o.name,o.get(key)))
need(len([k for k in own if k.startswith('Item')])%4==0,'item rows need 4');need(sum(k.startswith('Grid') for k in own)==8,'8 grid slots');cp=[own['CP %02d'%i]['station_m'] for i in range(sum(k.startswith('CP') for k in own))];need(cp==sorted(cp),'checkpoints out of order');rs=sorted(o['station_m'] for k,o in own.items() if k.startswith('Reset'))
print(n,'road markers checked |',len(cp),'checkpoints, at most',round(max(np.diff(cp))),'m apart |',len(rs),'resets, at most',round(max(np.diff(rs))),'m apart')
s=bpy.context.scene
for c in s.collection.children:
 for o in c.objects:
  if o.type!='MESH':continue
  need('Dye' in o.data.color_attributes,o.data.name+' has no colours');need(o.matrix_world.determinant()>0,o.name+' is mirrored')
need(not any(i.source=='FILE' for i in bpy.data.images),'holds image files');need(not bpy.data.libraries,'links other files');need(os.path.getsize('race-airport.blend')<1e8,'file over 100 MB')
size={}
with bpy.data.libraries.load(os.path.abspath('look/look.blend')) as (look,_):dressed=set(look.meshes)      # the finished look replaces these on purpose, look/check.py compares what they do to a car
for me in bpy.data.meshes:
 if not len(me.loops):continue
 co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);use=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',use);co=co[np.unique(use)];size[me.name]=(co.min(0),co.max(0),sum(len(p.vertices)-2 for p in me.polygons))
out=os.path.abspath('work/cache');script=os.path.abspath('../../Game/Tools/export_race.py');argv=sys.argv;sys.argv=['blender','--','race_FinalBoardingCall',out]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()) as said:exec(compile(open(script,encoding='utf8').read(),script,'exec'),{'__name__':'__main__','__file__':script})
sys.argv=argv;print('\n'.join(l for l in said.getvalue().splitlines() if l.startswith(('RACE','UPSIDE'))));folder=out+'/race_FinalBoardingCall';lay=json.load(open(folder+'/layout.json'))
T=[];I=[];N=[];geo={};g=[];bpy.ops.wm.read_factory_settings(use_empty=True)
for name,i in lay['meshes'].items():
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='%s/%s.glb'%(folder,i['file']));new=[o for o in bpy.data.objects if o not in before];me=next(o for o in new if o.type=='MESH').data
 co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);geo[i['file']]=co[t.reshape(-1,3)]
 if name in size and name not in dressed:a,b,k=size[name];need(np.abs(co.min(0)-a).max()<.02 and np.abs(co.max(0)-b).max()<.02,'%s came back with another size'%name);need(abs(len(t)//3-k)<=.01*k+2,'%s came back with %d triangles instead of %d'%(name,len(t)//3,k))
 if i['role']=='ground' and i['file'].startswith('Headlands'):g.append(co)
 for o in new:bpy.data.objects.remove(o)
for p in lay['places']:
 if p['role'] not in('solid','track_solid','drop'):continue
 M=np.array(p['matrix']);t=geo[p['mesh']]
 if p['mesh'].startswith('Flight_10_hull'):continue
 if p['mesh'].startswith('Flight_10_floor'):t=np.load('work/plane-boxes.npz')['tri']   # the game's own code makes the plane solid, see source/plane_code.py
 T.append((t@M[:3,:3].T+M[:3,3]).astype('f4'));I.append(np.full(len(t),len(N),'i4'));N.append(p['mesh'])
g=np.concatenate(g);q=np.load('work/land.npz');np.savez('work/collision-game.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(N),gx=q['x'][0],gy=q['y'][:,0],H=q['z'],water=-50.);need(np.abs(np.array([g[:,2].min()-q['z'].min(),g[:,2].max()-q['z'].max()])).max()<.02,'ground heights changed')
roles={r:sorted({p['mesh'] for p in lay['places'] if p['role']==r}) for r in ('solid','track_solid','drop')};print(len(geo),'parts came back,',len(N),'placed as solid:',roles,'| route length',round(lay['route']['length'],1),'jumps',len(lay['route']['jumps']),'bridges',lay['route']['bridges'],'cuts',len(lay['route']['cuts']))
print('\n'.join(['PROBLEM '+b for b in bad]) or 'all good');sys.exit(bool(bad))
