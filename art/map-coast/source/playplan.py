"""The playground: where the houses, kickers, trees and ships stand. Metres, one list per kind."""
ROOF=5.2            # a house from street to roof when it isn't sunk into the ground
STREET=5.6          # street level in both neighborhoods
# Houses are 12 x 12 m and stand wall to wall inside a block. (x, y, roof height, colour)
# Rows step down from north to south, so a new, slow car can hop from row to row too. Roofs in one row are level.
town=[(122,191,10.8,0),(134,191,10.8,1),(154,191,10.8,2),(166,191,10.8,0),
      (128,215,12.8,2),(140,215,12.8,0),(152,215,12.8,1),
      (130,167,9.4,1),(142,167,9.4,0),(154,167,9.4,2),(166,167,9.4,1)]
village=[(-111,66,10.8,2),(-99,66,10.8,0),(-87,66,10.8,1),
         (-105,90,12.8,1),(-93,90,12.8,2)]
houses=town+village
# Ground cut level for the streets: x0, x1, y0, y1
hollows=[(112,180,161,221),(-125,-73,60,90)]
# Banks onto the roofs: x0, x1, y0, y1 of the block, side it climbs from, roof height, how far out the curve starts.
# One smooth curve from the hill to the roof edge, flat enough at the top that a car stays on the roof.
banks=[(122,158,209,221,'N',12.8,32),(124,172,161,173,'S',9.4,20),(148,172,185,195.2,'E',10.8,34),(146,158,209,221,'E',12.8,34),
       (-111,-87,84,96,'N',12.8,23),(-93,-81,60,70.4,'E',10.8,32),(-117,-81,60,72,'S',10.8,27),(-117,-81,60,69,'W',10.8,30)]
# Launch humps at the north edge of the lower roofs: x, y of the block's middle, roof height, hump width. The rest of the edge stays flat.
# The southern town row has flatter ones ('low'), so a fast car lands on the middle roof instead of flying past it.
wedges=[(128,191,10.8,18),(160,191,10.8,18),(136,167,9.4,18,' low'),(160,167,9.4,18,' low'),(-105,66,10.8,18),(-87,66,10.8,8)]
# Plank bridges over the alleys between two blocks: x, y, roof height.
bridges=[(144,191,10.8)]
# Round kickers: x, y. They stand on ground that is faired to a plane first.
KICK_R=12.
kickers=[(-195,10),(-185,220),(120,55),(-160,165),(70,-20),(-60,155),(-145,20),(78,138),(-122,122),(-52,222),(182,98),(104,6)]
# The bridge deck, south and north edge. The boss is 6.7 m wide.
DECK=(-28.,-14.4)
# Road 1, metres along the path: the stretch that is faired, and the lowest point of the new dip.
CREST=(196.,256.);CREST_Z=9.75
# Beyond every ship: metres from the spawn to the middle of its sandbank, and the bank's half length and width.
BANK_AT=80.;BANK_L=31.;BANK_W=19.
SPIT=(1,1,-1,1)     # the side the shallow way back curves round
# Deeper water in the gorge: x, y, half sizes, bottom. The driving line down the middle stays shallow.
pools=[(1,6.4,6,4,-.85),(-3.2,-16,2.4,6,-.75),(5.6,-21,2.6,5,-.7),(5.2,-47,2.4,7,-.75),(-3.2,-39,2.2,5,-.65)]
spring=(1,19.6,5.6,3.6,15.1)
# The blowhole and the loot above it stand 2.65 m further north, clear of the wider bridge.
GEYSER_Y=-9.9
# Loot that moved: x, y, height. The two highest ones hang where only an upgraded car with boost flies past.
LIGHT=(75,-71)     # middle of the lighthouse hill, 17 m south of where it was
moved_loot={'Loot_05':(69,-69,14.),'Loot_06':(21,-44,22.5),'Loot_07':(13,-9.9,12.1),'Loot_12':(66,221,21.)}
# Speeds in m/s: a new car, with boost, and today's car, which is one with good upgrades, with boost.
NEW_CAR=(16.7,20.8);UPGRADED=(21.,26.4)
