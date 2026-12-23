"""Right after the belly flop, seen like in the game: the truck drives on, the crabs have made up their minds. Run by photo.py."""
look('kip','Run',1);p,a_=road(8.5,0);go=(road(13,0)[0]-p);back=V((-go.x,-go.y,0)).normalized();CAM=on(*(p+back*8.2+back.cross(Z)*1.2).xy,4.3);TGT=p-back*2.2+Z*1.1
M=lay(p,go);ground_=(.76,.45,.20,1)
for n in ('Belly Flop Crater','Belly Flop Judges'):
 o=place(still(CRATER,n),M@Matrix.Translation((0,0,.05)))
 for m in o.data.materials:
  if 'Ground color' in m.node_tree.nodes:m.node_tree.nodes['Ground color'].outputs[0].default_value=ground_
f=road(16.6,-.6)[0];truck(AR+'/monster-truck/monster-truck.blend','MONSTER TRUCK','nana-nitro',lay(f,road(21,-1.2)[0]-f));q=random.Random(5)
clips=[n for n in _ac if n.startswith('Wipeout')] or ['Wipeout']
for a,d in ((62,5.0),(84,6.4),(104,4.9),(128,6.2),(-60,5.2),(-82,4.8),(-100,6.3),(-126,5.6)):
 w=M.to_euler().z+radians(a);v=V((math.sin(w),-math.cos(w),0));g=on(p.x+v.x*d,p.y+v.y*d);kid(Matrix.Translation(g)@Matrix.Rotation(w+pi,4,'Z'),q.choice(clips),q.randrange(14,30))
crowd(80,[(8.5,0,8),(16.6,-.6,5)],[(f+Z*1.6,3.0),(p,3.2)],near=22,far=62);HI=on(*p.xy,0);views('crater',lens=27,high=16)
