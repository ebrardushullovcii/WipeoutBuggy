"""The open fonts for words painted on models. All are under the SIL Open Font License, so pictures made with them may be sold. Texts: screens/fonts/OFL-*.txt.

  sys.path.append(<the art folder>); from lettering import face
  font = face('Anton', 120)        like ImageFont.truetype, but 120 means the size the older pictures were painted in

Never paint words with a font that only comes with Windows or a Mac."""
import os
from PIL import ImageFont
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'screens', 'fonts')
# name: file, and how much larger it has to be so that its capitals are as high as those of the font it replaced
FACES = {
    'Anton': ('Anton-Regular.ttf', .79 / .86),                                # narrow and loud: posters, race numbers, number plates
    'Archivo Black': ('ArchivoBlack-Regular.ttf', .716 / .688),               # wide and heavy: signs
    'Barlow Condensed': ('BarlowCondensed-Bold.ttf', .88),             # narrow and plain: the small print below a sign
    'Barlow': ('Barlow-Bold.ttf', .712 / .70),                                # plain
    'Comic Neue': ('ComicNeue-Bold.ttf', .73 / .675),                         # by hand, tidy
    'Caveat Brush': ('CaveatBrush-Regular.ttf', .70 / .661),                  # by hand, with a brush
    'Playball': ('Playball-Regular.ttf', 1.),                                 # handwriting with a flourish
}


def path(name): return os.path.join(HERE, FACES[name][0])
def face(name, size): return ImageFont.truetype(path(name), max(1, round(size * FACES[name][1])))
