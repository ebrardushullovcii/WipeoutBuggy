"""Which paint sits where on the 6 x 6 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
navy cream red white teal steel
gold orange rub wood dark mint
snow frost ice beak tongue cobalt
fleece hazard cup amber bluelamp glint
letgo menu order flavor gauge back
mitten
'''.split()
GRID = 6                 # five spaces are still free
GLOW = {'amber', 'bluelamp', 'glint'}
SLUSH, GLASS = 100, 101  # no tiles: the slush and the clear plastic have materials of their own
