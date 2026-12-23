"""Which paint sits where on the coaches' own 2048 px map. Shared by paint.py and the kit. Pixels from the top left corner."""
SIZE = 2048
CLOTH = ['bluecloth', 'blueleg', 'bluedark', 'limecloth']    # Kicker's own tracksuit, dyed for Max's half, 512 px each
NAMES = '''fur handwood cream navy white orange gold coral
teal rub steel towel lime blue chalkboard wood
red yellow bone cooler water flash strap green'''.split()
REG = {n: (i * 512, 0, 512, 512) for i, n in enumerate(CLOTH)}
REG.update({n: (i % 8 * 256, 512 + i // 8 * 256, 256, 256) for i, n in enumerate(NAMES)})
PICTURES = ['plan', 'again', 'sixteen', 'tears', 'happy', 'badge']      # 682 x 384 px
REG.update({n: (i % 3 * 682, 1280 + i // 3 * 384, 682, 384) for i, n in enumerate(PICTURES)})
ALL = CLOTH + NAMES + PICTURES
GLOW = {'flash'}
SHEETS = []
