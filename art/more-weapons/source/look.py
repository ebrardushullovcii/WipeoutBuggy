# Quick looks, many per run: look.py <weapon> root:clip:frame:az:el:x,y,z:size ...   writes work/<weapon>_look.png tiles 0,1,2..
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/%s.py'%ARGS[0]).read());begin();build();studio();print('RESULT tris',{o.name:tris(o) for o in bpy.data.objects if o.type=='MESH'})
for i,q in enumerate(ARGS[1:]):
 r,c,f,az,el,t,sz=q.split(':');show([bpy.data.objects[k] for k in r.split('+')]);play(c);bpy.context.scene.frame_set(int(f));snapshot('%s_%02d'%(ARGS[0],i),float(az),float(el),[float(x) for x in t.split(',')],float(sz),(480,560),10)
