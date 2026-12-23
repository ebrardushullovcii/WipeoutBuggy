exec(read('finish.py').split('ran.seed(652)')[0])
exec('# distance haze'+part('finish.py','# distance haze','# reference imports'))
exec('def view'+part('finish.py','def view',"view('drive-road'"))
# Fragmented bands of cumulus above the four quadrants
ran.seed(313)
for j in range(96):
 t=tau*j/96;p=V((570+cos(t)*rand(908,1148),80+sin(t)*rand(485,705),rand(52,157)))
 b=Batch()
 for k in range(10):
  r=rand(9,31);q=p+polar(t+pi*.5)*rand(-45,45)+Z*rand(-8,8)
  b.ball(q,(r*1.83,r*1.47,r*rand(.31,.87)),'f5fcff',12,7)
 o=b.save('Trade clouds',flat,sky);o.visible_shadow=False
s.world.mist_settings.start=18;s.world.mist_settings.depth=267
s.cycles.samples=16;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
s.render.image_settings.color_mode='RGB'
s.render.resolution_percentage=100
view('start',startcar+V((-9.4,.76,3.22)),at(1,.94,1.83),25)
view('jump',air+V((7.52,-12.76,3.58)),air+V((-2.48,.67,-1.09)),31)
view('shortcut',(94,5.6,16.76),(144,-16,7.8),23)
view('chaos',at(1483,-4.51,2.46),at(1470,1.03,2.69),24)
view('finish',endcar-fwd(L)*11.1+right(L)*1.24+Z*2.78,at(L,-1.44,5.9),24)
o=view('overview',(629,-302,1240),(568,84,0),35);o.data.type='ORTHO';o.data.ortho_scale=1340;o.data.clip_end=3100
for tag,d in [('deck',114),('lip',366),('canyon',1614),('sweep',530),('red cut',1212),('red bridge',1253),('launch',352)]:
 view(tag,at(d,0,2.21),at(d+19,0,1.41),23)
