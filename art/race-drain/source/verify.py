"""Check the finished file: marker names against race-coast, where the markers stand, colours, and with a folder from the game's
race export also that every exported part comes back the same size. That writes work/collision-game.npz: what the game itself makes solid.
python source/verify.py [ArtCache/race_track]"""
import bpy,re,os,sys,json,numpy as np
sys.path[:0]=['source']
from route import *
bad=[]
def need(ok,what):
 if not ok:bad.append(what)
def marks(path):
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path));return {o.name:o for c in bpy.context.scene.collection.children if c.name[:2]=='10' for o in c.objects}
plain=lambda n:re.sub(r'-?\d+','#',n).replace('Needle Pier','<cut>').replace('Flume Nine','<cut>').replace('Carpool Lane','<cut>').replace('Express Shipping','<cut>')
coast={plain(n):sorted(k for k in o.keys()) for n,o in marks('../race-coast/race-coast.blend').items()}
own=marks('race-drain.blend');here={plain(n):sorted(k for k in o.keys()) for n,o in own.items()}
print('kinds of markers: coast',len(coast),'here',len(here),'| only on the coast:',sorted(set(coast)-set(here)),'| only here:',sorted(set(here)-set(coast)))
for k in set(coast)&set(here):need(set(coast[k])<=set(here[k]),'%s lacks %s'%(k,set(coast[k])-set(here[k])))
S=np.arange(-40,L+60,.5);lx,ly,lt=line(S);n=0
for name,o in own.items():
 p=o.matrix_world.translation;m=re.match('(CP|Line|Reset|Item|Grid)',name)
 if not m or 'main_m' in o:continue
 k=int(np.abs(S-o['station_m']).argmin());u=(p.x-lx[k])*sin(lt[k])-(p.y-ly[k])*cos(lt[k]);h=float(surface(S[k],u));n+=1;d=hypot(lx[k]-p.x,ly[k]-p.y)
 need(d<6 and -.1<p.z-h<1.15,'%s stands %.1f m off the line, %.1f m above it'%(name,d,p.z-h));f=o.matrix_world.to_3x3().col[1];need(f.x*cos(lt[k])+f.y*sin(lt[k])>.99,name+' points the wrong way')
 for lip,*_,gap in jumps:need(not(lip-20<o['station_m']<lip+gap+2),name+' stands in a jump')
for o in own.values():
 for key in ('target','trigger_target'):need(key not in o or o[key] in bpy.data.objects,'%s points to missing %s'%(o.name,o.get(key)))
need(len([k for k in own if k.startswith('Item')])%4==0,'item rows need 4');cp=[own['CP %02d'%i]['station_m'] for i in range(sum(k.startswith('CP') for k in own))];need(cp==sorted(cp),'checkpoints out of order');rs=sorted(o['station_m'] for k,o in own.items() if k.startswith('Reset'))
print(n,'road markers checked |',len(cp),'checkpoints, at most',round(max(np.diff(cp))),'m apart |',len(rs),'resets, at most',round(max(np.diff(rs))),'m apart')
s=bpy.context.scene;solid=0
for c in s.collection.children:
 for o in c.objects:
  if o.type!='MESH':continue
  need('Dye' in o.data.color_attributes,o.data.name+' has no colours');need(o.matrix_world.determinant()>0,o.name+' is mirrored')
need(any(m.name.startswith('Marine enamel') for m in bpy.data.materials),'Marine enamel is missing');need(not any(i.source=='FILE' for i in bpy.data.images),'holds image files');need(not bpy.data.libraries,'links other files');need(os.path.getsize('race-drain.blend')<1e8,'file over 100 MB')
if len(sys.argv)>1:
 lay=json.load(open(sys.argv[1]+'/layout.json'));size={}
 for name,i in lay['meshes'].items():
  if name in bpy.data.meshes:me=bpy.data.meshes[name];co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);use=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',use);co=co[np.unique(use)];size[i['file']]=(co.min(0),co.max(0),sum(len(p.vertices)-2 for p in me.polygons))
 T=[];I=[];N=[];geo={};g=[]
 for name,i in lay['meshes'].items():
  before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='%s/%s.glb'%(sys.argv[1],i['file']));new=[o for o in bpy.data.objects if o not in before];me=next(o for o in new if o.type=='MESH').data
  co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);geo[i['file']]=co[t.reshape(-1,3)]
  if i['file'] in size:a,b,k=size[i['file']];need(np.abs(co.min(0)-a).max()<.02 and np.abs(co.max(0)-b).max()<.02,'%s came back with another size'%name);need(abs(len(t)//3-k)<=.01*k+2,'%s came back with %d triangles instead of %d'%(name,len(t)//3,k))
  if i['role']=='ground' and i['file'].startswith('Headlands'):g.append(co)
  for o in new:bpy.data.objects.remove(o)
 for p in lay['places']:
  M=np.array(p['matrix'])
  if p['role'] in('solid','track_solid','drop') and p['mesh']!=lay['meshes']['Floating finish']['file']:t=geo[p['mesh']]
  elif p['role'] in('palm','plant') and re.match('Fir|Maple|Birch|Joshua|Palm',p['mesh']):a=np.arange(8)*pi/4;q=np.c_[.3*np.cos(a),.3*np.sin(a),0*a-1];w=q+[0,0,4.5];t=np.array([k for j in range(8) for e in [(j+1)%8] for k in ([q[j],q[e],w[e]],[q[j],w[e],w[j]])])
  else:continue
  T.append((t@M[:3,:3].T+M[:3,3]).astype('f4'));I.append(np.full(len(t),len(N),'i4'));N.append(p['mesh'])
 g=np.concatenate(g);q=np.load('work/land.npz');np.savez('work/collision-game.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(N),gx=q['x'][0],gy=q['y'][:,0],H=q['z'],water=0.);need(np.abs(np.array([g[:,2].min()-q['z'].min(),g[:,2].max()-q['z'].max()])).max()<.02,'ground heights changed');print(len(geo),'parts came back,',len(N),'of them placed as solid, roles',sorted({p['role'] for p in lay['places']}))
print('\n'.join(['PROBLEM '+b for b in bad]) or 'all good');sys.exit(bool(bad))
