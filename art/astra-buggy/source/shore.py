stage=bpy.data.objects.new('Shoreline • turntable',None);scene.objects.link(stage)
def shader(n,c1,c2,scale,bump,dist):
 m=mat(n,c1,0,.8)
 nt=mats[m].node_tree;p=nt.nodes.get('Principled BSDF')
 coord=nt.nodes.new('ShaderNodeTexCoord');coord.location=(-950,0)
 def noise(scale,loc):
  no=nt.nodes.new('ShaderNodeTexNoise');no.location=loc;no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=4
  nt.links.new(coord.outputs['Object'],no.inputs[0]);return no.outputs[0]
 c=nt.nodes.new('ShaderNodeValToRGB');c.location=(-330,300)
 for e,co,pos in zip(c.color_ramp.elements,[c1,c2],[.21,.78]):e.color=rgb(co);e.position=pos
 nt.links.new(noise(scale,(-680,250)),c.inputs[0]);nt.links.new(c.outputs[0],p.inputs[0])
 b=nt.nodes.new('ShaderNodeBump');b.location=(-310,-180);b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=dist
 nt.links.new(noise(154,(-690,-240)),b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
 return m
sand=shader('Dune • mica','e1ac6a','fff0bd',3.4,.67,.014)
sea=shader('Lagoon','06a9ac','74fff2',.49,.19,.005)
mats[sea].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.44
foam=mat('Suds','eefff9',0,.39,light=.19)
wet=shader('Foreshore','b78647','f3d59e',3,.3,.003)
deep=mat('Blue water','009ecd',.08,.47,light=.32)
bark=mat('Palm bark','9c5926',0,.7); bark2=mat('Palm rings','c08144')
leaves=[mat('Frond '+str(i),c,0,.54,light=.07) for i,c in enumerate(['177459','539d27','96c932','298e36'])]
rock=[mat('Stone '+str(i),c) for i,c in enumerate(['f4c187','dc8a4c','ad6944','fff0cf','975531'])]
def beachline(x):return 4.16+.24*cos(x*1.67)+.14*sin(x*3.84)+.13*x
start=len(objects)
box('Tidal flat',(0,0,-.091),(80,80,.118),sea)

rows=[]
for i in range(241):
 x=i*.117-14.04;y=beachline(x)
 rows.append([(x,-35,-.007),(x,-2.6,-.007),(x,2,-.007),(x,y-.6,-.01),(x,y-.016,-.03),(x,y+.51,-.078),(x,y+1,-.45),(x,-35,-.45)])
o=loft('Beach',rows,sand);o.data.materials.append(mats[wet])
for f in o.data.polygons:
 if f.index%8 in [3,4]:f.material_index=1
for k in range(8):
 for i in range(6):
  x=random.uniform(-8,6);l=random.uniform(.31,2.3);y=.44+k*1.28+random.uniform(-.28,.28)
  pts=[]
  for j in range(41):
   u=x+j*l/40;pts.append((u,beachline(u)+y+.061*cos(u*14),-.028 if k<4 else -.008))
  tube('Seafoam',pts,random.uniform(.013,.038),foam,5)
def palm(x,y,h,lean):
 P=lambda t:V((x+lean*t**1.4,y+.34*sin(t*pi),-.15+h*t))
 for i in range(16):
  a=P(i/16);b=P((i+1)/16);r=.052*h*(1-i/33)
  lathe('Palm',a,b-a,[(0,r),((b-a).length*.8,r*.89),((b-a).length+.018,r*.97)],bark if i%3 else bark2,9)
 for j in range(14):
  t=j*2.399;v=V((cos(t),sin(t),0));u=v.cross(Z);rise=.87-.054*j;L=h*random.uniform(.48,.81)
  rows=[]
  for i in range(20):
   k=i/19;c=P(1)+L*(v*k+Z*(rise*k-.806*k*k))
   w=L*.125*(.01+sin(pi*k)**.66)*(.58 if random.random()<.19 else 1)
   rows.append([c-w*(u+.48*Z),c+Z*.01,c+w*(u-.49*Z),c-Z*.041])
  loft('Palm sail',rows,random.choice(leaves))
for j in [-1,1]:
 for i in range(20):
  x=(4.19+random.random()*3.4)*j; y=random.uniform(2.57,5.17);r=random.uniform(.16,.856)
  ball('Shore boulder',(x,y,.052),(r,r*.87,r*.803),random.choice(rock),8,5,(random.random(),random.random(),random.random()))
 palm(4.36*j,3.113,3.416,-.372*j)
 palm(5.16*j,3.516,2.866,-1.12*j)
 for i in range(5):
  h=random.uniform(.75,3.2);x=(7.68+i*.99)*j
  ball('Atoll',(x,16,-.25),(2.05,1.55,h),rock[2],7,4,(.1,.33*j,.05*i))
  ball('Rainforest',(x,16,h-.548),(1.63,1.4,.624),leaves[1],8,5,(.1,.23*j,.05*i))
for i in range(760):
 x,y=random.uniform(-4.5,4.5),random.uniform(-3.45,3.4);r=.004+random.random()**4*.023
 if abs(x)<1.2 and abs(y)<1.89:continue
 ball('Coquina',(x,y,-.005),(r*1.41,r,r*.539),random.choice(rock),6,4,(0,.24,random.random()*pi))
# horizon
sky=mat('Trade wind','79dcff',0,1)
nt=mats[sky].node_tree;nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB')
for el,color,pos in zip(cr.color_ramp.elements,['c3fbff','18a3fd'],[0,.48]):el.color=rgb(color);el.position=pos
nt.links.new(tc.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs[2],cr.inputs[0]);nt.links.new(cr.outputs[0],em.inputs[0]);em.inputs[1].default_value=2.6;nt.links.new(em.outputs[0],out.inputs[0])
box('Backdrop',(0,28,7.9),(120,.13,16),sky)
for j in range(6):
 x=random.uniform(-20,20);z=random.uniform(1.6,4.9)
 for i in range(4):
  ball('Cumulus',(x+i,24,z),(2.19,1,random.uniform(.264,1.07)),foam,12,8)
for o in objects[start:]:o.parent=stage
# Surface gradient across the shallows
nt=mats[sea].node_tree;p=nt.nodes.get('Principled BSDF')
co=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(co.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs['Y'],ramp.inputs[0])
for e,value,color in zip(ramp.color_ramp.elements,[.545,.708],['53edd1','009bd3']):e.position=value;e.color=rgb(color)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.85;nt.links.new(p.inputs[0].links[0].from_socket,mix.inputs[1]);nt.links.new(ramp.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],p.inputs[0])
p.inputs['Emission Color'].default_value=rgb('00c8ed');p.inputs['Emission Strength'].default_value=.165
# organize the beach as six editable groups
for tag,key in [('Sand grains',['Coquina']),('Palms',['Palm']),('Waves',['Seafoam']),('Islets',['Atoll','Rainforest','Shore boulder']),('Sky • clouds',['Cumulus'])]:
 sel=[o for o in scene.objects if any(o.name.startswith(k) for k in key)]
 for o in sel:o.select_set(True)
 bpy.context.view_layer.objects.active=sel[0];bpy.ops.object.join();sel[0].name=tag;sel[0].select_set(False)
