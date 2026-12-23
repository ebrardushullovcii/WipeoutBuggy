"""Which paint sits where on the 6 x 6 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
navy cream red white teal steel
gold orange rub wood dark hazard
purple plum pink ply card fleece
scorch foam lilac violet rose sky
amber glint chart thanks lost lots
out moth badge wing velvet
'''.split()
GRID = 6                 # one space is still free
GLOW = {'lilac', 'violet', 'rose', 'sky', 'amber', 'glint'}
HALO = 100               # no tile: the see-through light has a material of its own
