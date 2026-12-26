"""Reads the lists of the maps' own models, Tools/pieces/<Map>.py. Needs neither Blender nor Unreal. docs/map-pieces.md explains the lists."""
import glob, os, re, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = {'PIECES': ('pieces', ''), 'HATS': ('hats', 'Hats')}  # the list in the file: the start of the .json's name, and what the set's folder has behind the map's name


def maps(): return sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HERE, 'pieces', '*.py')))


def read(name):
    path = os.path.join(HERE, 'pieces', name + '.py')
    if not os.path.exists(path): raise SystemExit(f'There is no list for {name}. There are: {", ".join(maps())}')
    return runpy.run_path(path)


def sets(name):
    """What a map brings: the name of the set, its .json, and its art files with their pieces."""
    said = read(name)
    return [(name + tail, f'{start}-{name}', said[key]) for key, (start, tail) in KINDS.items() if said.get(key)]


def loops(name):
    """Clips that go round. All others stop at their end."""
    return re.compile(read(name).get('LOOPS', '(?!)'))


def files(name): return [f for _, _, list_ in sets(name) for f in list_]


def without_glb(art): return sorted({f for name in maps() for f in files(name) if not os.path.exists(os.path.join(art, f + '.glb'))})


def glb(cache, name, file): return os.path.join(cache, 'pieces', name, 'glb', file.replace('/', '_') + '.glb')
