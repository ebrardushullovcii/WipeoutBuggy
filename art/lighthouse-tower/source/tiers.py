# One table drives the build, the pictures, the checks and the README.
# Start with the base parts. Then apply every tier the tower owns, Searchlight first, then Lookout, each from 1 up: show its parts, hide the ones listed.
BASE='GL_House GL_Counter GL_Shaft GL_Plate GL_Gallery GL_Yoke GL_Hood GL_Roof GL_Vane GL_LidTop GL_LidBottom GL_Brow_L GL_Brow_R GL_Eye GL_Iris GL_Pupil'.split()
PIVOTS='GL_Root GL_Sway GL_Crane GL_Yaw GL_Pitch'.split()
FLAPS=' S2_Flap_T S2_Flap_B S2_Flap_L S2_Flap_R'
TIERS={ # tier: what it does, what it looks like, show, hide
'S1':('Brighter bulb','The eye glows orange, with a sunburst of cooling fins','S1_Iris S1_Fins','GL_Iris'),
'S2':('The beam follows your car','A theater lamp frame with four flaps, and a seat for nobody','S2_Frame'+FLAPS+' S2_Seat',''),
'S3':('One very hot spot','**Magnifying glass**, 7 m across, on a steel arm','S3_Glass',''),
'S4':('Sunburn is contagious','Bright red and peeling, cream on her nose, a giant bottle of SPF 0','S4_Hood S4_Cream S4_LidTop S4_LidBottom S4_Shaft S4_Bottle','GL_Hood GL_LidTop GL_LidBottom GL_Shaft'),
'S5':('Second eye','A second eye on a stalk that looks the other way','S5_Stalk S5_Eye S5_Lid',''),
'S6':('High Noon','**Her head is a small sun** with a crown of flames, a cowboy hat, a sheriff\'s star and a belt of light bulbs. The second eye wears the hat\'s hat','S6_Sun S6_Flames S6_Corona S6_Hat S6_SmallEye S6_SmallHat S6_Badge S6_LidTop S6_LidBottom','S1_Fins S2_Frame'+FLAPS+' S3_Glass S4_Hood S4_Cream S4_LidTop S4_LidBottom S4_Bottle S5_Stalk S5_Eye S5_Lid GL_Roof GL_Vane'),
'L1':('Nearby towers reach farther','Binoculars as long as a bus. She only needs one half, so a gull lives in the other','L1_Binoculars',''),
'L2':('Helps towers farther away','Four long lines of signal flags from the gallery to the ground','L2_Flags',''),
'L3':('Lit surfers take more damage','**Prison searchlight tower**: steel frame, ring of lamps, red crosshair, peaked cap','L3_Frame L3_Ring L3_Cap','GL_Shaft GL_Plate GL_Roof GL_Vane'),
'L4':('Your weapons cover more ground','Car headlights as earrings, each as big as the buggy','L4_Hooks L4_Lamp_L L4_Lamp_R',''),
'L5':('One honk and every nearby tower shoots again','A brass horn 8 m long over her shoulder, held up by a crane','L5_Crane L5_Horn',''),
'L6':('Every tower on the map reaches much farther','**The eye floats free** above a striped pyramid, inside two turning brass rings, with small eyes around it like moons','L6_Pyramid L6_Glow L6_Band L6_Ring_A L6_Ring_B L6_Moons','GL_House GL_Counter GL_Gallery GL_Yoke GL_Hood L1_Binoculars L3_Frame L3_Ring L3_Cap L4_Hooks L4_Lamp_L L4_Lamp_R L5_Crane L5_Horn S2_Seat'+FLAPS),
}
LIFT={'S6':2.6,'L6':5.2}                        # GL_Crane goes up by this many metres at these tiers
EXTRA={ # never shown by a tier, the game switches them on
'GL_KO_Counter':'The sign back at zero. Swap it with GL_Counter when she is knocked out',
'GL_FX_Beam':'The beam, 30 m long. Child of the eye, starts at the pupil, runs along local -Y. Scale Y for the length',
'GL_FX_Spot':'Hot spot on the ground, 4.4 m across. Spin on Z, scale for the size',
'GL_FX_Burn':'Flames and smoke for the seat of a burning surfer\'s shorts, about 1 m tall',
'S3_FX_Beam':'With Searchlight 3 to 5, instead of GL_FX_Beam: from the eye to the glass',
'S3_FX_Focus':'Goes with it: from the glass down to one hot point, 24 m long. Runs along local -Y. Scale Y so the point meets the ground',
'L5_FX_Honk':'Three rings in front of the horn. Scale up and fade out with every honk',
}
def legal(s,l):return min(s,l)<=2 and max(s,l)<=6
def owned(s,l):return ['S%d'%i for i in range(1,s+1)]+['L%d'%i for i in range(1,l+1)]
def visible(s,l):
 on=list(BASE)
 for t in owned(s,l):on=[n for n in on+TIERS[t][2].split() if n not in TIERS[t][3].split()]
 return on
def lift(s,l):return max([LIFT.get(t,0) for t in owned(s,l)]+[0])
MIXES=[(s,l) for s in range(7) for l in range(7) if legal(s,l)]
