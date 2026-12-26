"""The desert's poke.py on the moon's gear: plays every frame of every clip and looks for gear going through anything. python poke.py small|kite|carrier|breaker"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
PAIRS = {'small': 'hood-head hood-arms hood-legs hood-body hood-board board-head board-arms board-legs balloon-head balloon-arms balloon-legs balloon-body balloon-hood',
         'kite': 'satellite-cords satellite-head satellite-arms satellite_face-cords satellite_face-head satellite_face-arms panels-cords panels-head panels-arms cable-head cable-arms cable-body dish-legs dish-body dish-head dish-arms aerials-cords aerials-wedgie',
         'carrier': 'helmet-disguise helmet-collar helmet-sleeves helmet-peeking_kids badge-coat badge-peeking_kids badge-sleeves tanks-peeking_kids tanks-sleeves tanks-gaps sign-coat sign-peeking_kids sign-feet sign-sleeves coat-peeking_kids coat-sleeves',
         'breaker': 'shirt-head sign-shirt sign-arms sign-head sign-rocks sign_cord-head sign_cord-shirt rocks-head rocks-hair rocks-shirt rocks-legs rocks-shorts rocks-grater rocks-boots boots-legs boots-shorts grater-hair grater-arms grater-shirt'}
borrow.run('poke', [(borrow.cut('poke', "PAIRS = {'small'", "\nif which == 'breaker'"), 'PAIRS = PAIRS[which].split()'), ('-desert', '-moon')] + borrow.OURS, globals())
