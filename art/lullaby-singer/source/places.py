# Where the nightcap sits on each tower, in the plain tower's own metres: x, y, z of the middle of the cap's opening, size (radius of the opening), and how far it leans forward and to the side in degrees.
# 'node' is the part it hangs on, so it turns and nods along. 'change' has the tiers that put something on the head: a is the first path, b the second. A change holds for the later tiers of that path too, until the next one.
# If both paths of a tower have a change, the higher one counts.
def P_(node,at,size,lean=(0,0),**change):return dict(node=node,at=at,size=size,lean=lean,change=change)
C_=lambda at,size,node=None,lean=(0,0):dict(at=at,size=size,node=node,lean=lean)
PLACES={
 'water-cannon':P_('RT_Tilt_X',(0,.9,13.55),1.75,b5=C_((0,.5,17.3),1.75),b6=C_((0,0,22.2),2.0)),
 'freezer':P_('Core_Penguin_Yaw',(0,.15,13.0),2.15,(6,0),a6=C_((0,-1.1,21.4),2.2)),
 'giant-fan':P_('GF_Tilt',(0,-.80,14.1),2.05,(13,0),a6=C_((0,.3,18.9),2.4),b6=C_((0,-.2,19.7),2.2)),
 'lightning-tower':P_('LW_Head',(0,-.05,12.2),2.6,(13,0),a3=C_((0,0,15.1),2.6),a5=C_((0,0,17.4),2.4),a6=C_((0,0,21.9),1.9)),
 'decoy-tower':P_('BP_Body',(0,0,11.7),3.3,a4=C_((0,-.95,23.9),3.0,'A4_Balloon'),a6=C_((0,-.4,23.0),2.7,'A6_Statue')),
 'ramp-tower':P_('KK_Head',(0,.2,15.4),1.6),
 'lighthouse-tower':P_('GL_Pitch',(0,.15,15.75),2.35,(6,0),a6=C_((0,0,18.7),2.2),b3=C_((0,-.6,18.8),2.3),b6=C_((0,.15,15.75),2.35,None,(6,0))),
 'whirlpool-tower':P_('GU_Lid',(0,-.1,11.75),1.95,a3=C_((0,2.95,16.2),2.4,'GU_Body'),a6=C_((0,1.6,17.4),2.4,'GU_Body'),b6=C_((-.1,.4,14.6),2.1)),
 'lifeguard-tower':P_('LP_Head',(0,0,14.95),1.6,b6=C_((0,-.1,21.6),1.7,'R6_Pad')),
}
def place(k,a,b):
 # node, at, size and lean for a tower with a tiers of the first path and b of the second
 p=PLACES[k];own=[]
 for path,n in(('a',a),('b',b)):
  c=[p['change']['%s%d'%(path,i)] for i in range(1,n+1) if '%s%d'%(path,i) in p['change']]
  if c:own.append(c[-1])
 q=max(own,key=lambda c:c['at'][2]) if own else p;return q['node'] or p['node'],q['at'],q['size'],q['lean']
# Eyelids to shut while a tower sleeps: degrees about the lid's own X, from its README. The other four have none, so their cap sits low on the forehead
EYES={'decoy-tower':{'BP_Lid_L':55,'BP_Lid_R':55},'ramp-tower':{'KK_Lid_L':68,'KK_Lid_R':68},'lighthouse-tower':{'GL_LidTop':40,'GL_LidBottom':-22,'S4_LidTop':40,'S4_LidBottom':-22,'S6_LidTop':40,'S6_LidBottom':-22},
 'whirlpool-tower':{'GU_Upper_L':60,'GU_Upper_R':60,'C3_Upper_L_L':60,'C3_Upper_L_R':60,'C3_Upper_R_L':60,'C3_Upper_R_R':60},'lifeguard-tower':{'LP_Lid_L':60,'LP_Lid_R':60}}
HIDE={'freezer':['Cap_Beanie']}      # its own hat pokes through the nightcap
ZZZ_SIZE=2.6      # metres for the biggest letter, the same on every tower
def zzz_height(size):return 1.75*size      # the letters start this far above the cap's opening
