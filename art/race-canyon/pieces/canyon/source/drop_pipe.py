"""The pipe section that falls at the three DROP signs, and the trestle it falls from.

  python source/drop_pipe.py          writes drop-pipe.blend

Both meshes keep the pivots of the plain shapes. Metres, Z up. Local -Y looks at the cars that arrive.
 Breakaway • cargo span   falls. Origin 7.5 m above the road, in the middle of it. The game lets it down by 7.35 m
 Breakaway • trestle      stays. Origin on the road
 Breakaway • trim         stays, only to look at: plumber, spanner, sign. Same origin as the trestle"""
from common import *
C=V((0,0,2.2));R0=1.78;TILT=-9.                                        # the falling pipe: middle, radius; the face looks down a little
def skin(x,a,h=0.):
 """A point on the front of the pipe: x along it, a metres up from the face's middle, h above the paint."""
 t=a/R0+radians(TILT);return V((x,-(R0+h)*cos(t),C.z+(R0+h)*sin(t)))
def on(x,a,h=0.):
 """A matrix on the skin: Z away from the pipe, Y up."""
 t=degrees(a/R0)+TILT;M=rot('X',90-t);M=Matrix.Translation(skin(x,a,h))@M;return M
def span():
 p=Part(3);b=p.enamel;A=Matrix.Translation(C)@rot('Y',90)
 hollow(p,A,-7.2,7.2,R0,[CORAL,CORAL2],22,2.05,.25,(1,1),2.4,(-2.42,2.42))
 for k in (-1,1):                                                      # the numbers of a pipe that has had a long life
  b.lathe([(R0+.012,k*6.45-.17),(R0+.012,k*6.45+.17)],22,FOAM,A,True,(False,False))
 wrap=lambda q:skin(q.x,q.y,.05+q.z)
 letters(b,'LOOK',1,CREAM,Matrix.Translation((0,0,0)),lambda q:skin(q.x-4.42,q.y+.1,.045),3.2,.012);letters(b,'UP',1,CREAM,Matrix(),lambda q:skin(q.x+4.35,q.y+.1,.045),1.98,.01)
 # a very worried face
 for s in (-1,1):
  M=Matrix.Translation(skin(s*.98,.72,-.32))@rot('X',90+4)@rot('Y',s*5);eye(p,M,.86,(-s*4,-14),36,CORAL2,'2aa6a8',88.,None,-s*13)
  q=[skin(s*x,a,.16+.05*(x>.6)) for x,a in ((.38,1.98),(.8,1.86),(1.3,1.62),(1.74,1.28))];b.tube([v+V((0,-.34,0)) for v in q],[.13,.17,.16,.09],8,mix(CORAL,NIGHT,.62),None,True)
 N=on(0,-.02,-.05);p.brass.lathe([(.3,0),(.3,.2)],10,BRASS[2],N);wheel(p,N@at(0,0,.36),.38,.1,GOLD,5)
 # mouth: open, wavy, with a row of teeth. Clear skin between it and the nose
 o=[(-.98,-1.42),(-.62,-1.52),(-.2,-1.44),(.2,-1.44),(.62,-1.52),(.98,-1.42),(.86,-1.1),(.45,-.86),(0,-.8),(-.45,-.86),(-.86,-1.1)]
 def blob(pts,h,col,k=1.):cx,cy=0,-1.14;b.add([skin(cx+(x-cx)*k,cy+(y-cy)*k,h) for x,y in pts]+[skin(cx,cy,h)],[[i,(i+1)%len(pts),len(pts)] for i in range(len(pts))],col,False,None,0)
 blob(o,.03,mix(CORAL,NIGHT,.55),1.13);blob(o,.045,'3a1626')
 up=[(-.66,-1.0),(-.45,-.9),(-.22,-.855),(0,-.84),(.22,-.855),(.45,-.9),(.66,-1.0)]
 for (x0,y0),(x1,y1) in zip(up,up[1:]):b.add([skin(x0+.012,y0-.2,.062),skin(x1-.012,y1-.2,.062),skin(x1-.012,y1,.062),skin(x0+.012,y0,.062)],[[0,1,2,3]],'fff6e6',False,None,.02)
 b.add([skin(x,y,.058) for x,y in ((-.42,-1.47),(-.2,-1.41),(.2,-1.41),(.42,-1.47),(.3,-1.26),(0,-1.2),(-.3,-1.26))],[list(range(7))],'ef7d78',False,None,0)
 # sweat, and two plasters where it has been mended before
 for x,a,s in ((-2.02,1.02,.23),(2.0,.4,.19)):p.drop.lathe([(.02,-.5),(.3,-.36),(.42,0),(.3,.42),(.1,.9),(.01,1.2)],10,'58c4ea',on(x,a,.05)@rot('X',-90)@Matrix.Scale(s*1.25,4),True)
 plaster(b,lambda x,y,h:skin(x,y,h),5.72,1.12,38,.72);plaster(b,lambda x,y,h:skin(x,y,h),5.72,1.12,-52,.72)
 # the sledge it lands on
 for x in (-5,-1.7,1.7,5):
  p.cedar.box((x,0,.27),(1.,3.6,.74),WOOD[int(x)%3],None,.09)
  for k in (-1,1):p.cedar.add([(x-.4,k*.75,.62),(x+.4,k*.75,.62),(x+.4,k*1.66,.62),(x-.4,k*1.66,.62),(x-.4,k*1.66,1.2),(x+.4,k*1.66,1.2)],[[0,1,2,3],[0,1,5,4],[3,2,5,4],[0,3,4],[1,2,5]],WOOD[(int(x)+1)%3],False,None,.03,(x,k*1.35,.8))
 return p
def trestle():
 p=Part(5);w=p.cedar;t=Part(7)
 for k in (-1,1):
  for x in (16.5,25.5):
   y=lambda z:2.4-1.5*(z+4)/11.9                                       # the legs lean like the plain ones
   for s in (-1,1):
    timber(w,(k*x,s*y(-4),-4),(k*x,s*y(7.7),7.7),.72,.72,WOOD[(int(x)+s)%3],.07);p.stone.box((k*x,s*2.02,-.9),(1.15,1.3,2.9),ROCK[0],None,.14)
   for z,q in ((1.35,.3),(4.9,.3)):timber(w,(k*x-.45,-y(z)-.3,z),(k*x-.45,y(z)+.3,z),.5,q,WOOD[2],.05)
   timber(w,(k*x+.42,-y(1.35),1.5),(k*x+.42,y(4.9),4.8),.4,.24,WOOD[1],.04);timber(w,(k*x+.42,y(1.35),1.5),(k*x+.42,-y(4.9),4.8),.4,.24,WOOD[0],.04)
   w.box((k*x,0,7.86),(1.3,3.7,.62),DARK,None,.08)
   for s in (-1,1):w.add([(k*x-.5,s*.9,8.1),(k*x+.5,s*.9,8.1),(k*x+.5,s*1.8,8.1),(k*x-.5,s*1.8,8.1),(k*x-.5,s*1.8,8.9),(k*x+.5,s*1.8,8.9)],[[0,1,2,3],[0,1,5,4],[3,2,5,4],[0,3,4],[1,2,5]],WOOD[1],False,None,.03,(k*x,s*1.5,8.35))
  # the pipe that stays
  a,c=(-29,-7.25) if k<0 else (7.25,29);A=Matrix.Translation((0,0,9.7))@rot('Y',90);hollow(p,A,a,c,1.75,[PIPE_A,PIPE_B],20,2.03,.25,(1,1),3.1,[k*q for q in (11.8,20.5)])
  # the arm under its end, and a strut
  w.box((k*11.5,0,7.6),(9.5,1.05,.7),WOOD[0],None,.09);timber(w,(k*8.6,0,7.5),(k*16.4,0,4.55),.5,.5,WOOD[1],.06)
  for x in (7.6,12.,15.6):p.brass.box((k*x,0,7.6),(.36,1.16,.8),BRASS[2],None,.04)
  # bolts that are not there any more
  for i,(y0,z0) in enumerate(((-1.55,.7),(-1.0,-1.35),(1.1,1.3))):t.brass.lathe([(.16,0),(.16,.12),(.09,.14),(.09,.55)],6,[BRASS[1],BRASS[1],BRASS[2]],at(k*(8.4+i*.75),(-.32,.1,.3)[i],8.0)@rot('Z',40*i)@rot('X',90-8*i)@at(0,0,-.2),False)
 # the plumber. He has just found the bolt that was still tight
 b=t.enamel;S=at(-10.75,-.3,11.86)@rot('Z',16)@Matrix.Scale(1.5,4);mole(t,S@at(0,0,.2))
 for s in (-1,1):b.lathe([(.05,-.06),(.24,0),(.3,.14),(.2,.3),(.03,.34)],10,'f39a94',S@at(s*.34,-.86,-.2)@rot('X',62)@Matrix.Diagonal((1,1.35,1,1)),True)
 # his cap
 b.lathe([(.56,1.36),(.52,1.58),(.36,1.78),(.05,1.86)],14,[RED,RED,mix(RED,'ffffff',.15)],S@at(0,.02,-.02),True,(True,True));b.box((0,-.62,1.4),(.8,.6,.08),mix(RED,NIGHT,.2),S,.03)
 # a spanner as long as he is, still on the flange
 Q=at(-7.62,-2.2,10.5)@rot('Y',-24);g=t.brass
 st='c9d3d2';b.box((0,0,1.7),(.34,.2,2.9),st,Q,.05)
 mine.slab(b,[(-.62,-.62),(-.28,-.62),(-.28,-.1),(.28,-.1),(.28,-.62),(.62,-.62),(.7,.0),(.42,.5),(-.42,.5),(-.7,.0)],-.17,.17,mix(st,'ffffff',.25),mix(st,NIGHT,.25),Q)
 # sign under the other arm
 W=at(11.5,-.62,5.95);
 for x in (-2.2,2.2):t.brass.tube([W@V((x,0,.8)),W@V((x,.3,1.4))],.05,5,BRASS[2])
 b.box((0,0,0),(5.9,.2,1.75),FOAM,W,.07);K=W@at(0,-.105,0)@F;flat(b,rect(2.82,.76),DEEP,K);letters(b,'PLUMBER',1,FOAM,K@at(0,.34,.015),None,4.5,.014);letters(b,'AT WORK',1,GOLD,K@at(0,-.36,.015),None,4.1,.014)
 # his bag
 T_=at(-13.6,-.2,11.42);b.box((0,0,.42),(1.5,.8,.8),RED,T_,.08);b.box((0,0,.86),(1.56,.86,.16),mix(RED,NIGHT,.3),T_,.04);b.tube([T_@V((-.4,0,.9)),T_@V((-.4,0,1.25)),T_@V((.4,0,1.25)),T_@V((.4,0,.9))],.06,6,SOOT)
 return p,t
if __name__=='__main__':
 M=fresh('Drop pipe');a,t=trestle()
 o=[span().save('Breakaway • cargo span',M,1,Matrix(),at(0,0,7.5),collection='09',stands='on DROP 1 to 3'),a.save('Breakaway • trestle',M,1,collection='07'),t.save('Breakaway • trim',M,0,collection='07')]
 [lighter(q,.35) for q in o];store('drop-pipe.blend')
