"""Redwater's ground: soft dunes with wind ripples, red rock in layers, dusty hardpan. One material for the whole ground.

Everything is worked out from the position in the world, the slope and the painted colour. So a road or a dune can move and
the look follows by itself. The painted colour stays what the game's import needs to tell sand from dirt.
Its alpha says how sandy a spot is: 1 sand, 0 rock or hard ground."""
import bpy,json,numpy as np
from brush import *
LAYERS=[(2.3,'bd452c'),(.75,'f6aa66'),(1.7,'d95f37'),(.42,'8b3036'),(2.5,'e97a40'),(.95,'ffcb86'),(1.5,'c64c31'),(.5,'7f2f3b'),(2.,'ef8d4f'),(.9,'d3553b')]   # thickness in metres, colour
TALL=sum(t for t,_ in LAYERS)
SAND=[(0.,'d98d68'),(.34,'f0b070'),(.63,'ffd28a'),(1.,'ffecba')]
def blur(a,n=1):
 for _ in range(n):
  for ax in (0,1):a=(np.roll(a,1,ax)+2*a+np.roll(a,-1,ax))/4
 return a
def finish(Z,C,sandy,plan):
 """Take the saw teeth out of the shores between sand and rock, and paint. Tower squares, roads and houses stay exactly level."""
 X0,X1,Y0,Y1=plan['extent'];YY,XX=np.mgrid[Y0:Y1+1,X0:X1+1].astype(float);keep=np.full(Z.shape,99.)
 for _,x,y,t,g in plan['sites']:keep=np.minimum(keep,np.hypot(XX-x,YY-y)-8)
 for g in plan['groups']:keep=np.minimum(keep,np.hypot(XX-g['x'],YY-g['y'])-max(hypot(*c) for c in g['corners'])-1)
 for r in plan['roads']:
  for x,y,_ in r[::8]:keep=np.minimum(keep,np.hypot(XX-x,YY-y)-7)
 keep=np.minimum(keep,np.maximum(np.maximum(-66-XX,XX-34),np.maximum(-150-YY,YY+92)))
 s=sandy.astype(float);shore=np.clip(blur(4*s*(1-s)+abs(blur(s,2)-s)*4,2)*1.6,0,1)*np.clip(keep/4,0,1);Z2=Z+(blur(Z,3)-Z)*shore
 a=blur(s,2);soft=blur(C,2);C2=C*(1-.8*np.clip(shore*1.3,0,1))[...,None]+soft*(.8*np.clip(shore*1.3,0,1))[...,None]
 return Z2,C2,a
def material():
 m=bpy.data.materials.new('Redwater • dunes and rock');m.use_nodes=True;E.nt=m.node_tree;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.86;b.inputs['Specular IOR Level'].default_value=.25
 g=E.node('ShaderNodeNewGeometry');P=E(g.outputs['Position']);px,py,pz=split(P);nz=split(E(g.outputs['Normal']))[2]
 v=E.node('ShaderNodeVertexColor',layer_name='Dye');dye=E(v.outputs[0]);alpha=E(v.outputs[1]);far=E(E.node('ShaderNodeCameraData').outputs['View Distance'])
 big=noise(P,.055,2.);mid=noise(P,.5);fine=noise(P,8.)                 # the three sizes of the game's shared noise
 sand=smooth(.43,.55,alpha+(mid-.5)*.55)
 rock=smooth(.05,.115,1.-nz+(mid-.5)*.075)
 # Sand. u runs with the wind. Broad brush strokes read at speed, ripples up close.
 u=px*.82+py*.57;w=py*.82-px*.57
 stroke=noise(vec(u*.34+big*2.4,w*.045,0.),1.,2.2);wave=fsin(u*7.2+mid*8.+big*30.);ripple=smooth(-.75,.95,wave)
 g0=E(E.node('ShaderNodeSeparateColor').outputs[1]);E.put(g0.k.node.inputs[0],dye)
 calm=smooth(.36,.5,big)*(1.-smooth(16.,62.,far))                        # ripples come in fields and fade out before they can flicker
 t=.12+g0*.62+(stroke-.5)*1.15+(big-.5)*.35
 dune=ramp(t,SAND);dune=times(dune,1.-(1.-ripple)*calm*.17);dune=times(dune,.93+fine*.14)
 # Rock in layers. Bends and chipped edges come from the noise, the order of the layers is the same everywhere.
 h=pz+(big-.5)*6.5+(mid-.5)*1.;x=E.m('FRACT',h*(1./TALL)+40.)
 stops=[];ledge=[];y=0.
 for i,(d,c) in enumerate(LAYERS):
  a,b1=y/TALL,(y+d)/TALL;top=mix(c,'ffe0ab',.28);out=.35+.65*(i%2)
  stops+=[(a+.004,mix(c,'5b2233',.22)),(a+.035*d,c),(b1-.012,top)];ledge+=[(a+.004,(out*.75,)*3),(b1-.012,(out,)*3)];y+=d
 stone=ramp(x,stops);step=ramp(x,ledge)
 stain=noise(vec(px*.9,py*.9,pz*.1),1.,2.5);stone=times(stone,.72+stain*.52);stone=times(stone,.9+fine*.2)
 # Hardpan: the painted colour with blotches, light grit, a film of blown sand, and cracks, because it hasn't rained since 1911
 grit=smooth(.64,.72,fine);crackle=noise(P,.42,2.);crack=(1.-smooth(.002,.013,E.m('ABSOLUTE',crackle-.5)))*smooth(.5,.6,mid)*(1.-smooth(25.,70.,far));hard=times(dye,.62+mid*.72);hard=lerp(hard,'8c3f33',crack*.38);hard=lerp(hard,'ffd392',grit*.38);hard=lerp(hard,'f3bd7c',smooth(.47,.66,stroke)*.6)
 col=lerp(lerp(hard,stone,rock),dune,sand);edge=sand*(1.-sand)*4.;col=times(col,1.-edge*.2)       # a thin shadow where sand meets rock
 E.put(b.inputs['Base Color'],col)
 bump=lerp(vec(mid*.5+fine*.12-crack*.16,0.,0.),step,rock);bump=lerp(bump,vec(ripple*calm*.22+stroke*.35,0.,0.),sand)
 n=E.node('ShaderNodeBump');n.inputs['Strength'].default_value=.6;n.inputs['Distance'].default_value=.42;E.put(n.inputs['Height'],E(bump.k));E.nt.links.new(n.outputs[0],b.inputs['Normal'])
 return m
def apply(o,Z,C,A,mat):
 me=o.data;n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);co[:,2]=Z.ravel();me.vertices.foreach_set('co',co.ravel())
 c=np.ones((n,4),'f');c[:,:3]=np.clip(C.reshape(-1,3),0,1)**2.2;c[:,3]=A.ravel();me.color_attributes['Dye'].data.foreach_set('color',c.ravel());me.materials.clear();me.materials.append(mat);me.update()
