"""Checks Road Trip's tables: every row whole, every name there, every challenge possible. The game skips a broken row without a word.

    python3 harness/trip_tables.py
"""
import csv, pathlib, re, sys
DATA = pathlib.Path(__file__).resolve().parent.parent / 'data'
bad = []
def read(name, must=True):
    path = DATA / f'{name}.csv'
    if not path.exists():
        if must: bad.append(f'{name}.csv is missing')
        return []
    rows = list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines()))
    for i, r in enumerate(rows[1:], 2):
        if len(r) != len(rows[0]): bad.append(f'{name}.csv line {i}: {len(r)} cells instead of {len(rows[0])}: {",".join(r)[:70]}')
    good = [dict(zip(rows[0], (c.strip() for c in r))) for r in rows[1:] if len(r) == len(rows[0])]
    seen = set()
    for r in good:
        key = r[rows[0][0]]
        if key in seen and name not in ('trip_exits', 'trip_toys'): bad.append(f'{name}.csv: {key} is there twice')
        seen.add(key)
    return good
def names(rows): return {next(iter(r.values())) for r in rows}

T = {p.stem: read(p.stem) for p in sorted(DATA.glob('trip_*.csv'))} # an exit has several lines
weapons, effects, enemies = read('weapons'), read('effects'), read('enemies')
ready = {r['Name'] for r in weapons if r.get('Ready', 'True') == 'True'}
cards = names(T['trip_cards']) | ready | names(effects)
cars, drivers, routes, sets = (names(T[f'trip_{x}']) for x in ('cars', 'drivers', 'routes', 'sets'))
lands = {r['Name'] for r in T.get('trip_zones', [])} or {n for r in T['trip_routes'] for n in re.split(r'[ |;]+', r.get('Lands', '')) if n and n != 'None'} | {r[c] for r in T['trip_routes'] for c in ('Start', 'End') if c in r}
levels = {'Easy', 'Medium', 'Hard', 'Wipeout'}
code = '\n'.join(p.read_text(encoding='utf-8-sig') for p in (DATA.parent / 'Game/Source/WipeoutBuggy').glob('*Trip*.cpp'))
counted = set(re.findall(r'(?:Count|Best)\((?:Trip, )?"(\w+)"', code)) | set(re.findall(r'FindOrAdd\("(\w+)"\)|Counted\.Add\("(\w+)"', code) and [a or b for a, b in re.findall(r'FindOrAdd\("(\w+)"\)|Counted\.Add\("(\w+)"', code)])
opens = {'Card': cards, 'Car': cars, 'Driver': drivers, 'Badge': sets, 'Feature': names(T['trip_features']), 'Trophy': names(T['trip_dares']), 'Ware': names(T['trip_shop']), 'Skill': names(weapons), 'Skill3': names(weapons), 'Target': names(enemies), 'Local': lands, 'Look': None, 'Money': None, 'Route': routes}
of = {'Beat': names(enemies), 'With': names(weapons), 'Trick': names(weapons), 'Super': names(weapons), 'Had': cards, 'Set': sets, 'Sight': names(T.get('trip_scenery', [])) or None, 'Land': lands, 'Route': routes, 'Car': cars}

# What reacts to the car has to stand somewhere, and do something the game knows.
things = names(T.get('trip_scenery', [])) | {m.split('^')[0].split('/')[-1] for r in T.get('trip_places', []) for m in r['Models'].split('+')[:1]}
for r in T.get('trip_toys', []):
    if r['Name'] not in things: bad.append(f"trip_toys.csv: {r['Name']} stands nowhere")
    if r['Do'] not in ('Turn', 'Sway', 'Bob', 'Drop', 'Bounce', 'Spin', 'Pop', 'Shoot', 'Jump', 'Spout', 'Wobble', 'Tip', 'Fly'): bad.append(f"trip_toys.csv: nothing knows how to {r['Do']}")
    if r['Do'] in ('Pop', 'Jump', 'Tip') and float(r['Again']) < 2: bad.append(f"trip_toys.csv: {r['Name']} needs 2 seconds to come back")

goals = T['trip_challenges'] + T['trip_goals']
every = names(goals)
twice = [n for n in names(T['trip_challenges']) if n in names(T['trip_goals'])]
bad += [f'{n} is in both tables of challenges' for n in twice]
words = {}
for g in goals:
    who = g['Name']
    kind, what = g['OpensKind'], g['Opens']
    if kind not in opens: bad.append(f'{who}: nothing knows how to open a {kind}')
    elif kind == 'Money':
        if not what.isdigit(): bad.append(f'{who}: {what} is no amount of money')
    elif opens[kind] is not None and what not in opens[kind]: bad.append(f'{who}: there is no {kind} {what}')
    parts = g['Count'].split('@')
    if parts[0] in of and len(parts) > 1:
        if of[parts[0]] is not None and parts[1] not in of[parts[0]]: bad.append(f'{who}: {g["Count"]} never happens')
        if len(parts) > 2 and parts[2] not in levels: bad.append(f'{who}: no level {parts[2]}')
    else:
        if parts[0] not in counted: bad.append(f'{who}: nobody counts {parts[0]}')
        if len(parts) > 1 and parts[1] not in lands | cars | drivers | routes | levels: bad.append(f'{who}: {g["Count"]} never happens')
    try:
        if float(g['Amount']) <= 0: bad.append(f'{who}: amount {g["Amount"]}')
    except ValueError: bad.append(f'{who}: amount {g["Amount"]}')
    if g['Scope'] not in ('Trip', 'Total'): bad.append(f'{who}: scope {g["Scope"]}')
    if g.get('After', 'None') not in every | {'None'}: bad.append(f'{who}: comes after {g["After"]}, which is not there')
    for c in ('Secret', 'WasOpen'):
        if c in g and g[c] not in ('True', 'False'): bad.append(f'{who}: {c} is {g[c]}')
    for c in ('DisplayName', 'What'):
        if re.search('[\u2013\u2014]', g[c]): bad.append(f'{who}: a dash in "{g[c]}"')
        if 'unlock' in g[c].lower(): bad.append(f'{who}: "{g[c]}" says unlock')
    if g['DisplayName'] in words: bad.append(f'{who} and {words[g["DisplayName"]]} are both called {g["DisplayName"]}')
    words[g['DisplayName']] = who
# Vacations: every car, driver, route and land is there, and every keepsake raises something the trip knows.
known = set(re.findall(r'(?:Sum|Mult|Stat)\("(\w+)"', code)) | {r.get('Stat') for r in T['trip_cards']} | {r.get('Stat2') for r in T['trip_cards']}
for v in T.get('trip_vacations', []):
    for c, of in (('Car', cars), ('Driver', drivers), ('Route', routes)):
        if v[c] not in of: bad.append(f'vacation {v["Name"]}: {c} {v[c]} is not there')
    for l in v['Lands'].split('|'):
        if l not in lands: bad.append(f'vacation {v["Name"]}: land {l} is not there')
for s in T.get('trip_stops', []):
    if s['Count'] not in counted | {'None', 'King'}: bad.append(f'stop {s["Name"]}: nothing counts {s["Count"]}')
for k in T.get('trip_keepsakes', []):
    for c in ('Stat', 'Stat2'):
        if k[c] != 'None' and k[c] not in known: bad.append(f'keepsake {k["Name"]}: nothing uses {k[c]}')
for m in T.get('trip_meetings', []):
    for c in ('GetA', 'GetB'):
        for e in m[c].split('|'):
            if not re.fullmatch(r'None|(Luck [\d.]+ )?(Heal|Hurt|Cash|Keep|Lose|Pick|Spare|Up|Chest|Gold) -?[\d.]+', e): bad.append(f'meeting {m["Name"]}: {c} says {e}')
# A circle can never be started.
after = {g['Name']: g.get('After', 'None') for g in goals}
for g in after:
    at, seen = g, set()
    while at in after and at not in seen: seen.add(at); at = after[at]
    if at in seen: bad.append(f'{g}: waits for itself')
# Something only its own challenge can give can't be needed for it.
only = {}
for g in goals:
    if g['OpensKind'] in ('Card', 'Car', 'Driver'): only.setdefault(g['Opens'], []).append(g)
for what, by in only.items():
    if all(what in g['Count'].split('@')[1:] for g in by): bad.append(f'{what}: opens only by using it')
kinds = {}
for g in goals: kinds[g['OpensKind']] = kinds.get(g['OpensKind'], 0) + 1
print(f'{len(goals)} challenges: ' + ', '.join(f'{n} {k}' for k, n in sorted(kinds.items(), key=lambda x: -x[1])))
print('\n'.join(bad)); print(f'{len(bad)} problems'); sys.exit(bool(bad))
