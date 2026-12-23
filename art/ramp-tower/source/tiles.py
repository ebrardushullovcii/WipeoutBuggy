"""Which paint sits where on the 6 x 6 map. Shared by paint.py and kit.py."""
NAMES='''fur furdark cream lime limedark navy
rub steel gold orange red teal
blue yellow white pink wood rope
coconut mouth flame glow deck mat
sign badge coach oooh digits watch
star warn spark belt plum gift'''.split()
GRID=6
GLOW={'flame','glow','spark'}
# score cards: 0 to 10 and an empty one, four across, three down
CELL=lambda k:((k%4)/4,1-(k//4+1)/3,(k%4+1)/4,1-(k//4)/3)
