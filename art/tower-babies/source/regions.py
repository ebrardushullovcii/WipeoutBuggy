"""Where everything sits on the babies' own map, 1024 x 1024. The lower quarter is empty, for the next baby."""
# taken from the map of last-weapons, so the new babies match the first six
COPIED = ('cream', 'white', 'navy', 'ink', 'orange', 'yellow', 'red', 'coral', 'teal', 'mint', 'aqua', 'gold', 'brass', 'chrome', 'steel', 'mouth',
          'tongue', 'tooth', 'brown', 'violet', 'pink', 'copper', 'glow', 'bolt', 'nose', 'lotion')
# new: bottom colour, top colour, roughness, metallic
NEW = {'porcelain': ('ddd6cc', 'fffdf6', .14, 0), 'paperroll': ('e4e2dc', 'ffffff', .8, 0), 'card': ('9a6a3c', 'cf9c62', .8, 0), 'lidteal': ('0b7f7a', '2cc4b4', .34, 0), 'plum': ('26126e', '4a2cb8', .36, 0), 'brow': ('d9cdb4', 'fffaf0', .7, 0)}
PX = {name: ((i % 16) * 64, (i // 16) * 96, 64, 96) for i, name in enumerate(COPIED + tuple(NEW))}
PX.update(amber=(0, 192, 320, 320), eyevio=(320, 192, 224, 224), bibglare=(544, 192, 256, 256), spiral=(800, 192, 128, 128), ermine=(800, 320, 128, 128), paper=(928, 192, 96, 256),
          bibgurgle=(0, 512, 256, 256), crest=(256, 512, 256, 160), filament=(512, 512, 192, 192))
R = {name: tuple(2 * v for v in box) for name, box in PX.items()}       # kit.py counts in 2048ths
