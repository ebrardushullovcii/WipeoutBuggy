"""The large pictures on a plain background: python closeups.py [sheet ...]. Writes work/<sheet>.jpg; needs Pillow."""
from studio import *
from PIL import Image

F = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../the-drop.blend'); W = os.path.dirname(F) + '/work'; IN = {'Regatta rower': [.85, 0, 1.225, -90], 'Boat wave': [-2.1, 0, -.15, 0]}
def crew(k, clip, f, wave=False, **p): return dict(show=['Rower', 'Rower oars', 'Rower hat %d' % k, 'Regatta boat %d afloat' % k] + ['Boat wave ramp', 'Boat wave foam'] * wave, place=IN, clip=clip, frame=f, **p)
def one(*n, **p): return dict(show=list(n), **p)
HEAD = dict(at=(.85, 0, 2.55), size=1.75)
SHEETS = dict(
    rower=(3, (620, 620), [one('Rower', 'Rower oars', 'Rower hat 7', place=IN, clip='Rower_Row', frame=1, az=-90, el=6, **HEAD), crew(5, 'Rower_Cheer', 11, az=-60, el=8, at=(.85, 0, 2.5), size=2.5), one('Rower', 'Rower oars', 'Rower hat 1', place=IN, clip='Rower_Cheer', frame=31, az=-125, el=8, at=(.85, 0, 2.85), size=2.5)]),
    fleet=(4, (560, 480), [crew(k, c, f, az=-52, el=13, at=(-.2, 0, 1.75), size=6.3) for k, c, f in ((1, 'Rower_Row', 1), (2, 'Rower_Row', 12), (3, 'Rower_Cheer', 11), (4, 'Rower_Row', 20), (5, 'Rower_Row', 16), (6, 'Rower_Cheer', 31), (7, 'Rower_Row', 30), (8, 'Rower_Row', 36))]),
    moves=(5, (450, 520), [crew(3, 'Rower_Sit_Up', f, az=-56, el=15, at=(.2, 0, 2.1), size=4.9) for f in (1, 26, 34, 68, 91)] + [crew(3, 'Rower_Bonk', f, az=-56, el=15, at=(.2, 0, 2.5), size=4.9) for f in (6, 14, 24, 34, 52)]),
    wave=(2, (900, 600), [crew(6, 'Rower_Row', 14, True, az=-38, el=17, at=(-4.5, 0, .6), size=14.5), crew(6, 'Rower_Row', 14, True, az=0, el=4, at=(-5, 0, 1.4), size=17)]),
    water=(3, (620, 620), [one('Drop crown water', clip='Drop_Crown', frame=k, az=0, el=15, at=(0, 0, 2.2), size=15) for k in (5, 11, 27)] + [one('Slurp water', 'Slurp foam', clip='Slurp_Loop', frame=9, az=0, el=12), one('Slurp water', 'Slurp foam', clip='Slurp_Loop', frame=9, az=0, el=16, at=(0, -1, 1.6), size=9), one('Sand spring water', 'Sand spring sand', clip='Sand_Spring', frame=8, az=0, el=12)]),
    signs=(2, (900, 600), [one('Sign • next drop today', az=14, el=5, size=7.4), one('Regatta start • now', az=66, el=4), one('Regatta stand • today', az=8, el=5), one('Regatta flag • now', az=0, el=4, size=2.6)]))
if __name__ == '__main__':
    for n in sys.argv[1:] or SHEETS:
        cols, (w, h), jobs = SHEETS[n]; sheet = Image.new('RGB', (w * cols, h * -(-len(jobs) // cols)))
        for i, j in enumerate(jobs): p = f'{W}/{n}-{i}.png'; shot(dict(j, file=F, out=p, px=(w, h), spp=24)); sheet.paste(Image.open(p), (i % cols * w, i // cols * h)); os.remove(p)
        sheet.save(f'{W}/{n}.jpg', quality=88)
