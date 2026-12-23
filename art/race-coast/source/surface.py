with np.load('work/land.npz') as fields:
 x,y,H,S,D,M,N,Q,F,B=[fields[k] for k in ['x','y','z','S','D','M','N','Q','F','B']]
def grid(tag,col,coords,color,mat,sel=None):
 z=coords[-1];n=z.shape[1];i=np.arange(z.size,dtype='i').reshape(z.shape)[:-1,:-1]
 f=np.stack([i,i+1,i+1+n,i+n],axis=2).reshape(-1,4)
 pts=np.stack(coords,axis=2).reshape(-1,3);cs=color.reshape(-1,3)
 if sel is not None:
  idx,f=np.unique(f[sel[:-1,:-1].ravel()],return_inverse=True);pts=pts[idx];cs=cs[idx];f=f.reshape(-1,4)
 me=data.meshes.new(tag);me.vertices.add(len(pts));me.vertices.foreach_set('co',pts.astype('f').ravel())
 me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype('i').ravel())
 me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
 me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));me.update()
 me.materials.append(mat);attr=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT')
 arr=np.ones((len(cs),4),'f');arr[:,:3]=cs;attr.data.foreach_set('color',arr.ravel())
 return obj(tag,me,col)
def mix(a,b,w):return a+(b-a)*w[...,None]
meadow=mix(rgb('46a339'),rgb('c8df42'),ease(-.83,.74,M+.64*N+.4*F))
meadow=mix(meadow,rgb('0d7950'),.7*ease(.05,1,Q-.33*F))
redland=mix(rgb('be5336'),rgb('ffad54'),ease(-.7,.74,M+.76*N+.43*F))
c=mix(meadow,redland,B)
grad=np.hypot(*np.gradient(H))/1.5
c=mix(c,mix(rgb('874746'),rgb('dc8052'),ease(-.7,.72,Q+.2*F+N)),ease(.56,1.16,grad+.15*Q))
c=mix(c,rgb('ffdb8c'),ease(4.9,.6,H+.54*N))
c=mix(c,rgb('a45c38'),.76*ease(3.1,.19,D-shoulder(S)+.4*F+.48*Q))
grid('Headlands • ground',land,(x,y,H),c,soil)
ocean=mix(rgb('0868ae'),rgb('02e0cb'),ease(-6.6,-.93,H+Q*.6+M))
ocean=mix(ocean,rgb('0868ae'),ease(65,149,D+M*8))
ocean=mix(ocean,rgb('c7fff5'),ease(-1.8,.1,H+.14*F))
ocean=mix(ocean,rgb('ffffff'),ease(-.49,-.1,H+.15*Q))
grid('Sea • shallow reef',sea,(x,y,.038*Q+.018*F),ocean,wet,H<4.5)
b=Batch();b.add([(-2300,-2300,-.16),(3500,-2300,-.16),(3500,2800,-.16),(-2300,2800,-.16)],[(0,1,2,3)],'0868ae');b.save('Sea • horizon',wet,sea)
# Continue the mesas and dunes over the edge of the presentation frame.
for sign,j in [(-1,0),(1,-1)]:
 ext=np.linspace(0,1,65)[:,None]
 xe=x[j:j+1 if j==0 else None]+ext*0
 ye=y[j]+sign*ext*365
 wave=np.sin(.052*xe+.03*ye)+np.cos(.044*ye-.023*xe)+np.sin(.086*xe-.069*ye)
 limit=ease(575,777,xe+.23*ye+16*wave)
 idx=j-sign*np.arange(65)*2
 # Continue eroded shelves, with the distant coast curving away from the lens.
 q0=M[idx]+.57*N[idx]+.36*F[idx]
 he=H[j]+ease(0,.16,ext)*(limit*(23+wave*2+q0*6)-8-H[j])
 ce=mix(c[j],mix(rgb('ae4933'),rgb('ffb762'),ease(-1,1,q0+.42*wave)),ease(0,.08,ext))
 ce=mix(ce,rgb('ffdb8c'),ease(4,0,he))
 def ordered(a):return a if sign>0 else a[::-1]
 grid('Hinterland',land,tuple(ordered(v) for v in (xe,ye,he)),ordered(ce),soil)
# Road colouring is independent of the terrain underneath. Keep Tread for the game material.
exec(read('tracks.py').split('tracks(road,T')[0].replace('offset[j,i]','offset.ravel()').replace('travel[j,i]','travel.ravel()'))
for a0,a1 in [(-37,362),(400,992),(1024,1636),(1672,L+30)]:
 a,u=np.meshgrid(np.linspace(a0,a1,ceil((a1-a0)*1.65)+1),np.linspace(-1,1,57),indexing='ij')
 x1,y1,h=cross(a,u*width(a));v=u*width(a)
 wave=np.sin(.23*a+.72*v)+np.sin(.71*a-.76*v)*.54+.46*np.sin(a*1.82+v*4.11)
 base=mix(rgb('f7bb72'),rgb('ffcf7f'),ease(-1.5,1.5,wave))
 base=mix(base,rgb('ec894b'),.54*ease(780,1360,a))
 c=mix(base,rgb('994427'),ease(.66,1.11,abs(u)+wave*.041)*.84)
 for offset in [-4,0,4]:
  rut=abs(abs(v-offset+.42*np.sin(a*.21+offset)+.29*np.sin(a*.13))-1.1)
  c=mix(c,rgb('a95934'),.26*ease(.76,.18,rut)*ease(-1.4,.7,wave))
 # Striped kerbs along both edges and faint bands across: they rush past and show how fast you are.
 band=ease(.62,.8,np.sin(a*2*pi/13));c=mix(c,rgb('e0924c'),.3*band*ease(1.02,.9,abs(v)/racing(a)))
 kerb=ease(racing(a)-1.15,racing(a)-.8,abs(v))*ease(racing(a)+.35,racing(a)+.05,abs(v));c=mix(c,np.where((np.floor(a/2.6)%2==0)[...,None],rgb('ff4924'),rgb('fff2cb')),.92*kerb)
 for p,q in crests:c=mix(c,rgb('ffe39a'),.75*ease(3.2,1.2,abs(a-p))*ease(1.0,.85,abs(v)/racing(a)))
 # Keep sand under an out-of-line touchdown but let the visible trail carry on.
 apron=ease(racing(a)-.5,racing(a)+1.5,abs(v))
 c=mix(c,mix(rgb('a7c348'),rgb('dd7438'),ease(745,971,a)),apron*(.91+.06*np.sin(v*1.2+a*.31)))
 ob=grid('Salt road • %04d'%a0,road,(x1,y1,h),c,soil)
 tracks(ob,v,a)
# Registration markers for progress, quick reset and packs.
for i,p in enumerate([0,74,341,463,586,720,897,975,1082,1187,1455,1580,1616,1730,1838,L]):
 marker('CP %02d'%i,p,clear_half_width=float(max(14,width(p))),order=i)
for i,p in enumerate(np.arange(-20,L+14,10)):
 if not any(l-21<p<l+gap+10 for l,g,m,h,gap in jumps):marker('Line %03d'%i,p)
for i,p in enumerate([-10,64,122,184,242,291,327,353,414,466,522,586,650,705,767,821,876,932,986,1036,1092,1153,1191,1244,1300,1360,1420,1473,1516,1573,1624,1688,1750,1806,1862,1910]):
 marker('Reset %02d'%i,p,0,.42)
for j,p in enumerate([55,238,454,610,778,945,1118,1278,1514,1756,1862]):
 for i,u in enumerate([-5.4,-1.8,1.8,5.4]):marker('Item %02d.%d'%(j,i),p,u,1)
for j,p in enumerate([-3,-10,-17,-24]):
 for i,u in enumerate([-3.5,3.5]):marker('Grid %02d'%(2*j+i+1),p,u)
del grad,meadow,redland,ocean,c,base
