import os
os.environ['VIEWS']='top'
os.environ['PCT']='190'
os.environ['SPP']='8'
os.environ['OUT']='work'
os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('shoot.py',encoding='utf8').read().split("for name in os.getenv('VIEWS'")[0])
# Single reusable studio rig. Ground and camera elevation follow each row.
for ob in bpy.data.objects:
 if ob.type=='MESH':ob.hide_render=True
s.render.film_transparent=True
s.render.resolution_x=1672;s.render.resolution_y=1014
s.world.node_tree.nodes['Background'].inputs[1].default_value=.738
for idx,(b,e) in enumerate([(b,e) for b in range(7) for e in range(7) if min(b,e)<=2]):
 x=(idx%11-5)*14.427;z=(1-idx//11)*26.98
 place(b,e,V((x,-z*.16,10+z))-Z*10,13,14 if e>=3 else 0,16)
ortho('all-pairs',161,9,(0,0,10.408))
