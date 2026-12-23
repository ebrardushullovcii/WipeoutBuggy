"""Which paint sits where on the 4096 px map. Shared by paint.py and kit.py. Everything counts in pixels from the top left corner."""
SIZE = 4096
# 40 square paints of 512 px, eight in a row
NAMES = '''suit suitdark suitgold suitstripe lining walnut walnutdark handwood
cream navy rub steel gold orange coral teal
cone goldcone haircloth face white paper yellow deck
glow bulb lipgloss mouth foamblue foamorange reelwood cable
plate panel deckfront dicefur label badge onair towel'''.split()
REG = {n: (i % 8 * 512, i // 8 * 512, 512, 512) for i, n in enumerate(NAMES)}
# 12 large pictures of 682 x 768 px below them: the ten sheets of the flip chart, the volume dial and the book
SHEETS = ['Nobody', 'Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Gurgle', 'Kicker', 'Glare', 'Whistler']
PICTURES = ['sheet' + n for n in SHEETS] + ['dial', 'book']
REG.update({n: (i % 6 * 682, 2560 + i // 6 * 768, 682, 768) for i, n in enumerate(PICTURES)})
ALL = NAMES + PICTURES
GLOW = {'glow', 'bulb', 'onair'}
