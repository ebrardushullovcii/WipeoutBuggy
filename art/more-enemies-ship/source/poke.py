"""The desert's poke.py on the ship's gear: plays every frame of every clip and looks for gear going through anything. python poke.py small|kite|carrier|breaker"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
PAIRS = {'small': 'board-head board-arms board-legs umbrella-body umbrella-head umbrella-arms umbrella-legs fruit-head fruit-arms',
         'kite': 'neck-cords neck-wings neck-head neck-arms swan-cords swan-head swan-arms ribbon-wings ribbon-cords ribbon-head ribbon-wedgie ribbon-legs menu-legs menu-body menu-head menu-arms',
         'carrier': 'hat-disguise hat-collar hat-sleeves hat-peeking_kids badge-coat badge-peeking_kids badge-gaps badge-sleeves badge-pockets wheel-coat wheel-peeking_kids wheel-sleeves wheel-feet wheel-disguise',
         'breaker': 'bib-shirt bib-arms bib-head bib-lobsters lobsters-head lobsters-hair lobsters-shirt lobsters-legs lobsters-shorts'}
borrow.run('poke', [(borrow.cut('poke', "PAIRS = {'small'", "\nif which == 'breaker'"), 'PAIRS = PAIRS[which].split()'), ('-desert', '-ship')] + borrow.OURS, globals())
