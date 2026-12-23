# drain_film.py [first] [last] [percent] [samples]: a drain opens on the coast road, surfers slide in and are gone, the plug drops back in. One JPG per frame in work/film.
# sucked() is how a surfer goes down, for the game too.
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));A_=[int(x) for x in sys.argv[sys.argv.index('--')+1:]];sys.argv=['shot.py','--','black-hole-drain'];__file__=HERE+'/shot.py'
exec(open(HERE+'/shot.py').read().replace('exec(SCENE)',''))
exec(open(SRC+'/hole.py').read());exec(open(SRC+'/drain.py').read().split('def drain()')[0].split('from regions4')[1].split('\n',1)[1])
F0,F1,PC,SP=(A_+[1,180,60,10][len(A_):])[:4]
SLIDE,DROP=40,25;SURF=[(18,60,0),(33,200,4),(48,300,2),(63,120,5),(78,230,1)]   # first frame, angle, look
def sucked(t,a0):
 # t: frames since he fell in. Forty frames round and down on his back, the last ten also tipping him upright, then Surfer_Flushed. In the drain's own space
 u=min(1,t/SLIDE);r=3.5-2.75*u**1.7;a=radians(a0)-3.6*u**1.5-1.0*u;o=V((sin(a),-cos(a),0));up=smoothstep(SLIDE-10,SLIDE,t);r*=1-up;z=zz(max(r,.9))+.50-.62*up
 if t<SLIDE:return 'Surfer_Swirled',1+int(t)%24,Matrix.Translation(o*r+Z*z)@frame(o.cross(Z),o,Z)@Matrix.Rotation(slope(max(r,1))*(1-up)+radians(62)*up,4,'X')
 return 'Surfer_Flushed',1+int(t-SLIDE),Matrix.Translation(Z*-.42)@frame(o.cross(Z),o,Z)
p,d,n=road(PL[0],PL[1]);c=on(p);cam=on(p+d*7.6-n*2.2,4.1);camera(cam,c+Z*.1,27);cull()
W=weapon('black-hole-drain');need_=sorted({sucked(f-s,a)[:2] for s,a,_ in SURF for f in range(s,s+SLIDE+DROP)});surfers(need_,big=())
DR=W['Drain'];PARTS_=[o for o in DR.children_recursive];M=Matrix(settle(height,c.x,c.y,radians(yaw(cam-c)),1.1)[0].tolist())
crowd(p-d*6,-d,26,6.8,12,keep=lambda q:(q-c).xy.length>6,look=tuple(c),bigs=0)
def drain_at(f):
 # which clip on which frame. Gulp instead of Swirl as soon as somebody is on the way down
 if f<=19:return 'Drain_Open',f
 if f>138:return 'Drain_Close',min(37,f-138)
 return ('Drain_Gulp' if any(SLIDE-16<f-s<SLIDE+DROP for s,_,_ in SURF) else 'Drain_Swirl'),1+(f-19)%48
S.cycles.texture_limit_render='1024'
mo=next(o for o in PARTS_ if o.name.startswith('Drain_Mouth'));H=Hole(M,2.1,.2);open_=[o for o in D.objects if o==GR or o.name.startswith('Switchback')];cut(open_,[H]);R_N=[]
for o in open_:
 for x in o.material_slots:
  t=x.material.node_tree
  # the radius of the opening, so it can follow Drain_Mouth
  R_N+=[q.inputs[1] for q in t.nodes if q.type=='MATH' and q.operation=='LESS_THAN' and abs(q.inputs[1].default_value-2.1)<1e-4]
print('RESULT lift',[round(M.translation.z-height(c.x+x,c.y+y),2) for x,y in((0,0),(1,0),(-1,0),(0,1),(0,-1),(4,0),(-4,0),(0,4),(0,-4))])
gpu();S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.use_persistent_data=True;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1600,900,PC;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95;OUT=ROOT+'/work/film';os.makedirs(OUT,exist_ok=True)
for f in range(F0,F1+1,A_[4] if len(A_)>4 else 1):
 ms=still(PARTS_,*drain_at(f),DR);v=DR.matrix_world.inverted()@mo.matrix_world.translation;now=put(ms,M)
 for q in R_N:q.default_value=v.x
 for s,a,l in SURF:
  t=f-s
  if 0<=t<SLIDE+DROP:k,g,L=sucked(t,a);now+=put(dict.__getitem__(ACTS,(k,g))[l],M@L@T(s=1/1.1))
  elif -30<t<0:
   # still running towards it, with the board
   o=V((sin(radians(a)),-cos(radians(a)),0));w=on(M@(o*(3.9-t*.11)));now+=put(KIDS[(f//3+l)%4*6+l],Matrix.Translation(w)@T(r=(0,0,yaw(c-w))))
 S.frame_set(1);S.render.filepath=OUT+'/%04d.jpg'%f;bpy.ops.render.render(write_still=True)
 for o in now:m=o.data;D.objects.remove(o);m.users or (m.name in D.meshes and m not in [x for v in[*ACTS.values(),KIDS] for y in v for x in y] and D.meshes.remove(m))
 print('RESULT frame',f,'%.0f s'%(time.time()-T0),flush=True)
