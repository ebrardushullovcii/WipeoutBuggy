"""The icon: python icon.py -> icons/angry-goat.png, with the light and sticker outline of Grandpa's icon."""
import os

HERE = os.path.dirname(os.path.abspath(__file__)); ROAD = os.path.join(HERE, '..', '..', 'road-items', 'source')
code = open(os.path.join(ROAD, 'icon.py'), encoding='utf8').read()
a, z = code.index('def pose():'), code.index("sys.argv = ['icon.py', NAME]")
code = code[:a] + """def pose():
    global az, el
    az, el = 12, 6
    return [still(n, 'Goat_Mad', 24, I4) for n in ('Goat_Mesh', 'Goat_Towel')]


""" + code[z:]
code = code.replace('NAME = sys.argv[-1]', "NAME = 'angry-goat'")
__file__ = os.path.abspath(__file__)
exec(compile(code, 'icon.py', 'exec'))
