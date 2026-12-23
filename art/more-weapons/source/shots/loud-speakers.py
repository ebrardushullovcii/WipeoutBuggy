# The bass drops, the ring rolls out, and one tower breaker finds it far too good
# PLACE 4 120
W=weapon('loud-speakers');surfers([('Surfer_Loud',f) for f in(1,5,9,14,19)],big=(1,15));breakers([('Breaker_Headbang',f) for f in(1,7,13)])
p,d,n=road(PL[0],PL[1]);h=yaw(-d);cp=p+d*1.5
buggy(cp,h+64,0,0,[(piece(W['Speakers'],'Speakers_Beat',5),spot(SPOTS_['Speakers'][0]))])
put(piece(W['BeatRing'],'BeatRing_Pulse',12),Matrix.Translation(on(cp,.02))@tilt(cp.x,cp.y)@T(r=(0,0,yaw(d)+16),s=.82))
pl=[]
for i in range(900):
 a,r=U(0,tau),U(4.4,17);q=cp+V((cos(a)*r,sin(a)*r,0));s_=(q-p).dot(n);e=(q-cp).dot(d)
 if abs(s_)>7.4 or e>1.0 or abs(r*.98-6.0)<1.0 or any((q-w).xy.length<1.15 for w in pl):continue
 if len(pl)>74:break
 pl.append(q)
 if r<11:put(ACTS['Surfer_Loud',(1,5,9,14,19)[i%5]],Matrix.Translation(on(q))@T(r=(0,0,yaw(cp-q)+U(-25,25))))
 else:walker(q,yaw(cp-q)+U(-15,15))
for a,s_,f in((-6.6,-3.3,13),(-7.4,3.2,7)):
 q=on(cp+d*a+n*s_);[D.objects.remove(o) for o in list(ACT.objects) if o.type=='MESH' and (o.matrix_world.translation-q).xy.length<1.7 and o.name.startswith(('Kip','Riptide','Knuck','surfer'))];put(ACTS['Breaker_Headbang',f],Matrix.Translation(q)@T(r=(0,0,yaw(cp-q)+20)))
camera(on(cp+d*5.6-n*2.0,3.1),on(cp-d*2.4,2.25)+n*.5,25)
for o in ACT.objects:
 if 'BeatRing' in o.name:
  # nothing right in front of the lens
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if (o.matrix_world@v.co-S.camera.location).length<4.6],context='VERTS');bm.to_mesh(o.data);bm.free()
render()
