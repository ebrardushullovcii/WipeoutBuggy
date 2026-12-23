# Category 6 clears a road: runs inside shots.py
import random;random.seed(11);rand=random.uniform
stage.beach(S,9.5,((-23,9.5,2.2),(27,9.4,-2.2)),py=7)
stage.col('Coral','ff562a');stage.col('Cream','fff4c8');stage.col('Mint','00c9b6')
for n,c,e in(('Gust','f4fffb',.35),('Gust2','a6eef2',.3),('Gust3','54cfe0',.25)):
    stage.col(n,c,e);b=bpy.data.materials[n].node_tree.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.7;b.inputs['Roughness'].default_value=.3
def tubem(pts,r,m,n=8):
    vs=[];fs=[];N=len(pts)
    for i,p in enumerate(pts):
        w=(pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized()
        if not i:u,v,w=stage.frame(w)
        else:v=w.cross(u).normalized();u=v.cross(w)
        q=r(i/(N-1));vs+=[p+q*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)]
        if i:fs+=[(i*n-n+j,i*n-n+(j+1)%n,i*n+(j+1)%n,i*n+j) for j in range(n)]
    return stage.raw(S,'Gust',vs,fs,m,True)
# the road
def lane(x):return -2.2+1.5*sin(x*.09)
for s,y0 in((-1,-5.2),(1,5.2)):
    for j in range(-26,34):
        for w,z,m in((.25,-.004,'Foreshore'),(.17,.004,'Cream' if j%2 else 'Coral')):stage.ribbon(S,'Road',[((x,lane(x)+y0-w,z),(x,lane(x)+y0+w,z)) for x in(j+1,j+.5,j)],m)
    for j in range(-8,12):
        x=j*2.9;y=lane(x)+y0+s*.45
        if abs(x+9)<5.4:continue
        stage.cylinder(S,'Post',(x,y,-.05),(x,y,.85),.11,'Palm bark',.09);stage.cylinder(S,'Cap',(x,y,.6),(x,y,.86),.112,'Coral' if j%2 else 'Mint')
# tower
T=build.place('h6t2',(-9.6,0,0),14,37,9,34);bpy.context.view_layer.update()
tl=T['GF_Tilt'].matrix_world;C0=build.tower.C-build.tower.H
mouth=tl@(C0+V((0,-4.6,.0)));ax=(tl.to_3x3()@V((0,-1,0))).normalized();ax.z=max(ax.z,-.12);ax.normalize()
sea=V((21,25,12.5))
def flow(t):
    """out of the mouth, along the road, then up and away over the water"""
    a=mouth;b=mouth+ax*15+V((0,0,-3.2));c=V((17,2,5.5));d=sea
    return a*(1-t)**3+b*3*(1-t)**2*t+c*3*(1-t)*t*t+d*t**3
def fr(t):
    w=(flow(min(1,t+.01))-flow(max(0,t-.01))).normalized();u=V((0,0,1)).cross(w).normalized();return u,w.cross(u),w
def helix(a,t,r,k=7.5):u,v,w=fr(t);return flow(t)+(u*cos(a+k*t)+v*sin(a+k*t))*r
R=lambda t:1.7+4.2*t**1.2
for i in range(34):
    a=tau*i/34+rand(-.1,.1);t0=0 if i%2 else rand(.08,.4);t1=min(1.0,t0+rand(.4,.7));k=rand(.55,1.08);w=rand(.07,.24)
    tubem([helix(a,-.0+t0+(t1-t0)*j/44,R(t0+(t1-t0)*j/44)*k,5.2) for j in range(45)],lambda t,w=w:.02+w*sin(pi*min(1,.06+t*.94))**.8,('Gust','Gust2','Gust','Gust3','Gust2')[i%5])
for i in range(34):
    a=rand(0,tau);t0=rand(.05,.85);k=rand(.3,1.25);tubem([helix(a,t0+.09*j/10,R(t0)*k) for j in range(11)],lambda t:.01+.05*sin(pi*t),'Gust',6)
# loose twisters hunting on the road, borrowed from his head
for (x,y,sc,turn) in((6.6,-3.6,1.12,-20),(16.5,1.5,1.45,-35)):
    for nm,face in(('GF_H5_Tornado_R',0),('GF_H5_Face_R',1)):
        o=build.lib.PARTS[nm].copy();o.parent=None;S.s.collection.objects.link(o);o.hide_render=False;o.location=(x,y,0);o.scale=(sc,)*3;o.rotation_euler=(radians(8),0,radians(turn)) if face else (radians(8),0,radians(turn))
    for q in range(16):
        a=rand(0,tau);r=rand(.5,1.9)*sc;stage.cylinder(S,'Dust',(x+r*cos(a),y+r*sin(a),.02),(x+r*cos(a),y+r*sin(a),rand(.1,.45)),rand(.12,.42),'Dune • mica',.03,8)
# crowd
def poses(name,frames):
    with bpy.data.libraries.load(stage.ART+'/surfers/'+name+'.blend') as(a,b):b.objects=a.objects
    for o in b.objects:S.s.collection.objects.link(o)
    out=[]
    for f in frames:
        S.s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();out.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in b.objects if o.type=='MESH'])
    for o in b.objects:o.hide_render=True
    return out
kids=poses('surfer',[1,7,13,19]);boss=poses('tower-breaker',[1,12,24])
def actor(p,b=False,rot=(0,0,0)):
    for m in random.choice(boss if b else kids):
        o=bpy.data.objects.new('Surfer',m);S.s.collection.objects.link(o);o.location=p;o.rotation_euler=tuple(map(radians,rot));k=rand(.96,1.08);o.scale=(k,)*3
for i in range(38):                       # already airborne
    t=.5+.5*i/37;a=rand(0,tau);p=helix(a,t,R(t)*rand(.55,1.1));c=flow(t);p.y=c.y-abs(p.y-c.y);actor(p+V((0,0,.2)),i%7==3,(rand(-160,160),rand(-50,50),rand(0,360)))
for x,y in((9.5,-6.2),(11.4,-3.0),(12.8,-5.4),(13.5,-.8),(15,-4.0),(18.2,-5.6),(19.5,-2.4),(20.8,-6.0),(21.5,.5),(22.6,-3.8)):
    actor((x,y,rand(.0,.9)),x in(15,20.8),(rand(-38,-15),rand(-12,12),rand(-125,-70)))     # skidding backwards
for x,y,z,b in((6.4,-3.4,3.9,0),(7.8,-3.9,2.7,0),(5.2,-4.4,2.4,0),(16.2,1,5.0,1),(18.3,.6,3.7,0),(14.9,.6,3.4,0)):actor((x,y,z),b,(rand(40,140),rand(-60,60),rand(0,360)))
# splashes out at sea
for i in range(11):
    x=5+2.3*i+rand(-1,1);y=rand(13,21);h=rand(2.2,4.2)
    for q in range(9):
        a=tau*q/9+rand(-.2,.2);d=stage.polar(a);l=rand(.9,2.2)
        tubem([V((x,y,-.05))+d*l*t+V((0,0,h*(2.6*t-2.3*t*t))) for t in[j/8 for j in range(9)]],lambda t:.27*(1-t)+.03,'Gust' if q%2 else 'Gust2',6)
    for q in range(2):actor((x+rand(-.6,.6),y,-.5+q*1.0),False,(180 if q else 150,rand(-20,20),rand(0,360))) if q==0 else None
# the buggy using his tailwind for a jump
S.car.hide_render=False;S.root.location=(1.1,-14.2,1.9);S.root.rotation_euler=(radians(-14),radians(6),radians(52))
for i in range(7):
    y0=-15.0+.75*(i%3-1)+rand(-.2,.2);z0=.5+.32*(i%4);w=rand(.05,.11);tubem([V((-9.2+i*.5+j*.48,y0+.25*sin(j*.3+i),z0+.006*j*j)) for j in range(17)],lambda t,w=w:.01+w*sin(pi*t),'Gust' if i%2 else 'Gust2',7)
B['Sun'].rotation_euler=(.62,-.45,.3)
for l_ in('Surf bounce','Edge'):B[l_].data.energy*=1.05
stage.camera(S,(3.5,-40,5.4),(2.0,0,9.5),32.5,dof=11)
