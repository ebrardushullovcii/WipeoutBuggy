for k in list(bind):
 if k.split(".")[0] in ["pelvis","breast","neck","tail","wing","forewing","primaries","tip","thigh","hock","web","bib","waist","chest","keel","saddle","tie"]:
  a=bind[k][0];bind["shape_"+k]=(a,a+Z*35,k)
arm=bpy.data.armatures.new('Crumbs | Seabird');rig=bpy.data.objects.new('Captain_Rig',arm);s.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for key,(a,b,parent) in bind.items():
 eb=arm.edit_bones.new(key);eb.head=a*.001;eb.tail=b*.001
 if parent:eb.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
o.parent=rig;mod=o.modifiers.new('Skin | Crumbs','ARMATURE');mod.object=rig
groups={k:o.vertex_groups.new(name=k) for k in bind}
for j,w in enumerate(weights):
 for key,val in (w if type(w)==dict else {w:1}).items():
  if 'shape_'+key in bind:key='shape_'+key
  groups[key].add([j],val,'REPLACE')
arm.display_type='STICK'
cats={k:arm.collections.new(k)for k in ['Pilot','Expression','Dress','Silhouette']}
for b in arm.bones:
 for old in list(b.collections):old.unassign(b)
 c='Silhouette' if b.name.startswith('shape') else 'Expression' if b.name.startswith(('jaw','eye','orbit','brow','fry')) else 'Dress' if b.name in signals+['cap','tie.L','tie.R'] else 'Pilot'
 cats[c].assign(b)
cats['Silhouette'].is_visible=False
def mat3(rot,tr):return M.Translation(tr*.001)@rot.to_4x4()
def frame(d,v):
 a=norm(d);b=norm(a.cross(v));return cols(a,b.cross(a),b)
def move(m,p):return (m@(p*.001))*1000
def direction(a,b,u,v):return frame(b,v)@frame(a,u).transposed()
def make(drive,t=0):
 out={}
 def pose(name,pos,q=I,scale=None):
  a=bind[name][0]
  out[name]=mat3(q,pos)@mat3(I,-a)
  if 'shape_'+name in bind:out['shape_'+name]=mat3(q@(M.Diagonal(V(scale)) if scale else I),pos)@mat3(I,-a)
 def aim(name,st,en,ref=Z,ref2=Z,scale=None):
  pose(name,st,direction(bind[name][1]-bind[name][0],en-st,ref,ref2),scale)
 pose('root',Z*0)
 bounce=sin(3*t)+.26*sin(6*t)
 if drive:
  C=V((-333+10*sin(t),7+3*sin(2*t),1485+7*bounce))
  rot=R('Z',6*sin(t)+1.4*sin(3*t))@R('Y',-2-3*sin(t+.25))@R('X',1+1.8*sin(3*t-.5))
  P=V((-299,70,866));Q=V((-299,15,1140));N=V((-299,6,1273+3*bounce))
  pose('pelvis',P,I,(.305,.185,.85))
  pose('waist',V((-299,71,922)),I,(.295,.185,1))
  pose('keel',V((-299,66,1023)),I,(.285,.20,1))
  pose('breast',Q,I,(.335,.26,1))
  pose('chest',V((-299,-9,1217)),I,(.72,.385,1))
  pose('bib',V((-299,-6,1283+2*bounce)),R('X',0),(.79,.46,.52))
  pose('neck',N,R('X',3),(.89,.73,1.23))
  pose('saddle',V((-299,55,837)),I,(.96,.37,.62))
  pose('tail',P+V((0,10,9)),R('X',64),(.35,.25,.31))
 else:
  C=V((-13,-48,813));rot=R('Z',8)@R('Y',3)@R('X',-3)
  pose('pelvis',Z*318);pose('breast',Z*461);pose('neck',Z*606)
  pose('tail',bind['tail'][0])
  for nm in ['waist','keel','chest','saddle','bib']:pose(nm,bind[nm][0])
 pose('head',C,rot)
 blink=exp(-((t-4.06)/.195)**2) if drive else 0
 for d,sd in [(-1,'.R'),(1,'.L')]:
  nm='tie'+sd
  a=bind[nm][0]
  if drive:pose(nm,move(out['shape_bib'],a),R('Y',4*sin(3*t+d*.5))@R('X',-2+2*sin(t*3)),(.79,.46,.52))
  else:pose(nm,a)
  nm='orbit'+sd
  pose(nm,move(out['head'],bind[nm][0]),rot@M.Diagonal(V((1,1,1-.23*blink))))

 for name in ['eye.L','eye.R','brow.L','brow.R','jaw','cap','fry']:
  a=bind[name][0];pt=move(out['head'],a);q=rot
  if drive:
   if name=='fry':q=rot@R('Y',6*sin(3*t-.65)+2*sin(6*t))
   if name=='cap':q=rot@R('X',1.4*sin(3*t-.85)+3)
   if name.startswith('eye'):
    pt+=rot@X*(4*sin(t+.65)-3*blink)
    q=rot@M.Diagonal(V((1,1,1-.23*blink)))
   if name.startswith('brow'):pt-=rot@Z*13*blink
   if name=='brow.L':pt+=rot@Z*5*sin(2*t)
  pose(name,pt,q)
 pt=move(out['cap'],flagstart)
 for j,name in enumerate(signals):
  if drive:q=R('Z',[-6,-16,-35,-36,-29][j]+8*sin(2*t-.86*j))@R('Y',[11,30,25,-10,9][j]+10*sin(3*t-.92*j))@R('X',-16+10*sin(2*t-j*.6))
  else:q=R('Z',[-48,-32,-40,-30,-41][j])@R('Y',[-6,-31,-54,-43,-15][j])@R('X',-9)
  if drive:q=q*1.22
  pose(name,pt,q);pt+=q@(chain[j+1]-chain[j])
 for d,sd in [(-1,'.R'),(1,'.L')]:
  th,sh,ft,u,f,p,b=[k+sd for k in ['thigh','hock','web','wing','forewing','primaries','tip']]
  A,B,D,S,E,W=[bind[k][0]for k in [th,sh,ft,u,f,p]]
  if drive:
   a=P+V((d*99,-14,-32));h=V((-299+d*104,-269,842));l=V((-299+d*91,-231,638))
   aim(th,a,h,Y,Y,(.43,.39,2.17));aim(sh,h,l,X,X,(.84,.84,1.69))
   pose(ft,l,R('X',-68),(.72,.58,.7))
   S=V((-299+d*120,0,1258+4*bounce))
   E=V((-299+d*223,3,1158+d*13*sin(t)))
   up=V((0,-.539,.842));axis=X.cross(up)
   angle=.16*sin(t)+.047*sin(2*t+.5)
   turn=M.Rotation(angle+d*.74,3,axis)
   grip=V((-299,-92,1133))+turn@X*d*191
   tangent=turn@up;rad=turn@X*d
   W=grip-axis*54+rad*48
   aim(u,S,E,Z,Y,(1.09,.67,.66));aim(f,E,W,Z,tangent,((W-E).length/133,.54,.57))
   q=direction(d*X,axis-rad*.12,Z,tangent)
   pose(p,W,q,(.79,.76,.63))
   pose(b,W+q@X*d*61,direction(d*X,axis*.64-rad,Z,tangent),(.78,.76,.63))
  else:
   a=A;h=B+V((d*18,d*20,0));l=D+V((d*24,d*39,0))
   aim(th,a,h,Y,Y);aim(sh,h,l,Y,Y);pose(ft,l,R('Z',d*17))
   if d<0:
    E=V((-362,-82,674));W=V((-263,-153,830));g=V((-112,-217,927))
    ref=V((.7,0,-.6))
   else:
    E=V((276,20,472));W=V((263,-97,397));g=V((127,-180,386));ref=V((0,-.37,1))
   aim(u,S,E,Z,V((-.15,-.38,1)) if d<0 else Z);aim(f,E,W,Z,ref)
   q=direction(d*X,g-W,Z,ref)
   pose(p,W,q);pose(b,W+q@X*d*78,q@R('Z',d*-10))
 return out
exec(open('source/key.py').read())
