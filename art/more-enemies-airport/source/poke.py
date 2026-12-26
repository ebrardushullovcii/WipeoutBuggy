"""The desert's poke.py on the airport gear: plays every frame of every clip and looks for gear going through anything. python poke.py small|kite|carrier|breaker"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
PAIRS = {'small': 'board-head board-arms duck_head-head duck_head-arms duck_head-legs cap-arms cap-duck_head label-body label-legs',
         'kite': 'vest-head vest-arms vest_things-cords vest_things-head belt-cords belt-head belt-arms belt-legs mask-head mask-arms mask-cords card-head card-arms card-body card-belt',
         'carrier': 'hat-disguise hat-collar hat-sleeves hat-peeking_kids badge-coat badge-peeking_kids badge-gaps badge-sleeves scarf-sleeves scarf-disguise scarf-peeking_kids tray-coat tray-peeking_kids tray-feet tray-disguise',
         'breaker': 'sign-arms sign-head sign-cases sign_cord-head cases-head cases-hair cases-legs cases-shorts cases-cans case_things-head case_things-legs cans-hair cans-arms'}
borrow.run('poke', [(borrow.cut('poke', "PAIRS = {'small'", "\nif which == 'breaker'"), 'PAIRS = PAIRS[which].split()'), ('-desert', '-airport')] + borrow.OURS, globals())
