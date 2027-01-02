# six tiers side by side. env: P=storm|overcharge
exec(open('stage.py').read())
path_=os.getenv('P','storm');gap=9.7
bloom();beach(26,75,500,(34,-20,8),200,60);backdrop(120,60,(9,1,8),100,22,(5,1,5))
lights((.70,-.34,.5),((-16,-26,26),9000,14),((10,16,26),9000,12))
num=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','screens','fonts','ArchivoBlack-Regular.ttf'))
nm=[col('Navy','203648')]
for i in range(6):
 x=(i-2.5)*gap;t=i+1
 tower(t if path_=='storm' else 0,t if path_=='overcharge' else 0,V((x,0,0)),yaw=-x*.35,head=-3,jaw=3+t,extra={'O5_Arm':('Z',-30)})
 for k,off in enumerate((0,)):
  c=bpy.data.curves.new('Number','FONT');c.body=str(t);c.font=num;c.size=2.3;c.extrude=.12;c.bevel_depth=.05 if not k else 0;c.align_x='CENTER'
  o=B.new('Number',c);s.collection.objects.link(o);o.location=(x*(98-7.6)/98,-7.6+off,.04);o.rotation_euler=(radians(80),0,0);c.materials.append(bpy.data.materials[nm[k]]);c.offset=0 if not k else .045
root.location=(-17.9,-9.0,0);root.rotation_euler.z=radians(24)
for x,y,h,l in((-40,16,13,3),(39,17,12,-3),(-20,22,9,1.5),(18,24,9,-1.5)):palm(x,y,h,l)
cx=.0 if path_=='storm' else 1.1
shoot('path-'+path_,(cx,-98,5.5),(cx,0,10.9),56,False,0)
