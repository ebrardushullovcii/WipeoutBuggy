"""Which paint sits where on the 7 x 7 map. Shared by paint.py and kit.py."""
NAMES = '''
ink mauve tip iron woodtip lead hair
knit sock apron quilt gown gold steel
cream teal orange navy red wood rope
white iris lidskin blush mouth rub yellow
grass brick roof slate sun leaf plank
days plate chart clock hop class abc
window lantern screen napface peepface crossface bean
'''.split()
GRID = 7
GLOW = {'window', 'lantern', 'screen'}
GLASS = 100              # no tile: the see-through glass has a material of its own
