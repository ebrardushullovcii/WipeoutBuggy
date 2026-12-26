"""Which sounds the import brings into the game. build_round.py uses it, and so does test_sound_names.py, so it needs no Unreal.

A row of art/sound/sounds.csv counts when its name stands in quotes in the C++ code ("evolve", or "king_burp#2" for one version), when it's a whole
cell of a table in data (map_events.csv names the water's sounds), or when it's a driver's line, whose name the code puts together."""
import csv, glob, io, os, re


def read(path):
    with open(path, encoding='utf-8-sig') as f: return f.read()


def wanted(table, code, data):
    """table: the text of sounds.csv. code: the folder with the C++ files. data: the folder with the game's tables."""
    rows = list(csv.DictReader(io.StringIO(table)))
    said = set()
    for f in glob.glob(os.path.join(code, '*.*')): said |= set(re.findall(r'"([a-z][a-z0-9_]*)(?:#[^"\n]*)?"', read(f)))
    for f in glob.glob(os.path.join(data, '*.csv')):
        for row in csv.reader(io.StringIO(read(f))): said.update(row)
    return {r['Name'] for r in rows if r['Name'] in said or r['Group'] == 'Drivers'}
