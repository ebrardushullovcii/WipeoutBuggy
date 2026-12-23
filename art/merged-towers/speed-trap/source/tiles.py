"""Which paint sits where on the 7 x 7 map. Shared by paint.py and the kit of the lifeguard tower."""
NAMES = '''
navy cream orange teal red yellow gold
steel brass rub wood timber white dark
hivis check hazard leather waffle paper pinkpaper
pencil graphite rubber mirror dish sand
bulb redlamp bluelamp amber board2
mug_kip mug_coco mug_finn mug_luna mug_bo mug_june vacant
ticket pad limit speed shame patrol badge
'''.split()
GRID = 7                 # three spaces are still free
GLOW = {'bulb', 'redlamp', 'bluelamp', 'amber', 'speed'}
