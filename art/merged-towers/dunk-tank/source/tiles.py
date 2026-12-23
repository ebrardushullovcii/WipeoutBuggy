"""Which paint sits where on the 6 x 6 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
navy cream red white teal steel
gold orange rub wood dark mint
yellow trunks target coin baseball straw
amber glint beak_ prices towels him0
him1 you pool lamp plaid shoe
'''.split()
GRID = 6                 # six spaces are still free
GLOW = {'amber', 'glint', 'lamp'}
SPLASH, POOL, GLASS = 100, 101, 102      # no tiles: the water and the glass have materials of their own
