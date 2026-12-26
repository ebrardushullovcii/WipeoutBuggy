"""The desert's poke.py on the farm gear: plays every frame of every clip and looks for gear going through anything. python poke.py small|kite|carrier|breaker"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
PAIRS = {'small': 'board-head board-arms eggs-head eggs-arms eggs-legs flag-head flag-arms flag-legs',
         'kite': 'crow_head-cords crow_head-wings crow_head-head crow_head-arms crow_body-cords crow_body-wings claws-head claws-arms claws-cords tail-cords tail-arms tail-head tail_feather-arms tail_feather-head board-legs board-body board-head board-arms',
         'carrier': 'disguise-collar disguise-sleeves disguise-peeking_kids bell-coat bell-peeking_kids bell-sleeves udder-feet udder-coat udder-sleeves tag-peeking_kids tag-sleeves cow_tail-coat coat-peeking_kids coat-sleeves'}
borrow.run('poke', [(borrow.cut('poke', "PAIRS = {'small'", "\nif which == 'breaker'"), 'PAIRS = PAIRS[which].split()'), ('-desert', '-corn')] + borrow.OURS, globals())
