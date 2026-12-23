"""Which paint sits where on the 7 x 7 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
navy cream red white teal steel gold
orange rub wood dark mint snow frost
ice beak tongue cobalt fleece amber bluelamp
glint mitten waffle toast berry vanilla choco
card pink lemon real prices lost sold
plate hat sample cardboard lick cold
'''.split()
GRID = 7                 # seven spaces are still free
GLOW = {'amber', 'bluelamp', 'glint'}
CLEAR = 101              # no tile: clear ice has a material of its own
