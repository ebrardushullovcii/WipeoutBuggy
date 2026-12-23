exec(open('source/stage.py').read())
def light():
 s=bpy.context.scene
 for o in s.objects:
  if o.type=='LIGHT':print(o.name,o.data.energy,o.data.color[:])
 print(s.world.node_tree.nodes.get("Background").inputs[1].default_value)
s=stage();light()
view=os.getenv("VIEW","faces")
if view=='faces':
 a=add('surfer',(-.46,0,0),.25)
 for o in a:
  if 'Riptide' in o.name:o.hide_render=True
 add('tower-breaker',(.566,.6,-.34),-.19,.89)
 shoot('faces',(0,-3.44,1.67),(0,-.362,1.575),57,7)
elif view=='lineup':
 bpy.data.objects['Palms'].scale.x=1.19
 bpy.data.collections['SUNSKIPPER 05 | Game mesh'].hide_render=False
 add('surfer',(-2.37,-1.03,0),.296)
 add('tower-breaker',(2.802,-.89,0),-.261)
 s.frame_set(8)
 shoot('lineup',(.91,-11.91,3.05),(.553,-.81,1.335),49,6)
elif view=='back':
 add('surfer',(-1,0,0),3)
 add('tower-breaker',(1,0,0),3.24)
 shoot(view,(-.28,-7.37,2.4),(0,0,1.4),49,5)
