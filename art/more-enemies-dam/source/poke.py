"""The desert's poke.py on the dam gear: plays every frame of every clip and looks for gear going through anything. python poke.py small|kite|carrier|breaker"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
PAIRS = {'small': 'board-head board-briefs board-arms iron-head iron-arms iron-legs briefs-arms briefs-body briefs-legs windsock-body windsock-head windsock-arms windsock-briefs windsock-legs windsock-iron',
         'kite': 'moth_head-cords moth_head-wings moth_head-head moth_head-arms moth_body-cords moth_body-wings snack-cords snack-arms snack-head scarf-wings scarf-cords scarf-moth_body scarf-head scarf-wedgie scarf-legs grub-head grub-arms grub-wedgie grub-cords drawer-legs drawer-body drawer-head drawer-arms',
         'carrier': 'hat-disguise hat-collar hat-sleeves hat-peeking_kids badge-coat badge-peeking_kids badge-gaps badge-sleeves badge-pockets radio-coat radio-sleeves radio-collar clipboard-coat clipboard-peeking_kids clipboard-sleeves clipboard-feet clipboard-disguise coat-peeking_kids coat-sleeves',
         'breaker': 'shirt-head sign-shirt sign-arms sign-head sign-pillows sign_cord-head sign_cord-shirt pillows-head pillows-hair pillows-shirt pillows-legs pillows-shorts pillows-nightcap pillows-slippers slippers-legs slippers-shorts nightcap-hair nightcap-arms nightcap-shirt'}
borrow.run('poke', [(borrow.cut('poke', "PAIRS = {'small'", "\nif which == 'breaker'"), 'PAIRS = PAIRS[which].split()'), ('-desert', '-dam')] + borrow.OURS, globals())
