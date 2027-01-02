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
# The weapons and merges only Road Trip has are in tables of their own, with the columns of the usual ones.
ARMS = {'trip_arms': 'weapons', 'trip_arm_levels': 'weapon_levels', 'trip_arm_merges': 'super_weapons', 'trip_arm_evolutions': 'weapon_evolutions', 'trip_arm_evolution_stats': 'weapon_evolution_stats', 'trip_arm_signs': 'card_signs', 'trip_arm_leaves': 'leaves', 'trip_arm_effects': 'merge_effect_stats'}
both = {usual: read(usual) + T.get(mine, []) for mine, usual in ARMS.items()}
weapons, effects, enemies = both['weapons'], read('effects'), read('enemies')
ready = {r['Name'] for r in weapons if r.get('Ready', 'True') == 'True'}
cards = names(T['trip_cards']) | ready | names(effects)
cars, drivers, routes, sets = (names(T[f'trip_{x}']) for x in ('cars', 'drivers', 'routes', 'sets'))
lands = {r['Name'] for r in T.get('trip_zones', [])} or {n for r in T['trip_routes'] for n in re.split(r'[ |;]+', r.get('Lands', '')) if n and n != 'None'} | {r[c] for r in T['trip_routes'] for c in ('Start', 'End') if c in r}
levels = {'Easy', 'Medium', 'Hard', 'Wipeout'}
code = '\n'.join(p.read_text(encoding='utf-8-sig') for p in (DATA.parent / 'Game/Source/WipeoutBuggy').glob('*Trip*.cpp'))
counted = set(re.findall(r'(?:Count|Best)\((?:Trip, )?"(\w+)"', code)) | set(re.findall(r'FindOrAdd\("(\w+)"\)|Counted\.Add\("(\w+)"', code) and [a or b for a, b in re.findall(r'FindOrAdd\("(\w+)"\)|Counted\.Add\("(\w+)"', code)])
opens = {'Card': cards, 'Car': cars, 'Driver': drivers, 'Badge': sets, 'Feature': names(T['trip_features']), 'Trophy': names(T['trip_dares']), 'Ware': names(T['trip_shop']), 'Skill': names(weapons), 'Skill3': names(weapons), 'Target': names(enemies), 'Local': lands, 'Look': None, 'Trim': names(T['trip_trims']), 'Money': None, 'Route': routes}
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
# Freight: the customer, the picture, the stats and what it can't stand.
ways = {'Hurt', 'Land', 'Ram', 'Drift', 'Boost', 'Always', 'Slow', 'Fast', 'Near', 'Quiet', 'Ring', 'Blast', 'Surprise'}
known |= names(T['trip_shop']) and {r['Stat'] for r in T['trip_shop']} | {w.split()[0] for r in T['trip_luggage'] for w in r['Stats'].split('|')}
pictures = DATA.parent / 'art/screens/img/icons'
for f in T.get('trip_freight', []) + T.get('trip_customers', []):
    for c in ('Stats', 'Better', 'Worse'):
        for w in f.get(c, 'None').split('|'):
            if w.split()[0] not in known: bad.append(f'{f["Name"]}: nothing uses {w}')
    for w in f.get('Rules', 'Hurt').split('|'):
        if w.split()[0] not in ways: bad.append(f'{f["Name"]}: nobody knows the rule {w}')
    if f.get('Customer', f['Name']) not in names(T['trip_customers']): bad.append(f'{f["Name"]}: there is no customer {f["Customer"]}')
    if not (pictures / f'{f["Icon"]}.png').exists(): bad.append(f'{f["Name"]}: no picture {f["Icon"]}.png')
for m in T.get('trip_meetings', []):
    for c in ('GetA', 'GetB'):
        for e in m[c].split('|'):
            if not re.fullmatch(r'None|(Luck [\d.]+ )?(Heal|Hurt|Cash|Keep|Lose|Pick|Spare|Up|Chest|Gold) -?[\d.]+', e): bad.append(f'meeting {m["Name"]}: {c} says {e}')
# What a trip's own weapons need to be whole.
for mine, usual in ARMS.items():
    if mine in T and (DATA / f'{mine}.csv').read_text().splitlines()[0] != (DATA / f'{usual}.csv').read_text(encoding='utf-8-sig').splitlines()[0]: bad.append(f'{mine}.csv has other columns than {usual}.csv')
    for n in names(T.get(mine, [])) & names(read(usual)): bad.append(f'{mine}.csv: {n} is in {usual}.csv too')
titles = {}
for r in both['weapons'] + effects + T['trip_cards']:
    if r['DisplayName'] in titles: bad.append(f'{r["Name"]} and {titles[r["DisplayName"]]} are both called {r["DisplayName"]}')
    titles[r['DisplayName']] = r['Name']
mine, recipes = T.get('trip_arms', []), {r['Name']: r for r in both['super_weapons']}
goal_for = {(g['OpensKind'], g['Opens']) for g in goals}
members = set(' '.join(r['Members'] for r in T['trip_sets']).split())
for r in mine:
    n, super_ = r['Name'], r['Kind'] == 'Super'
    levels_ = sorted(int(x['Level']) for x in both['weapon_levels'] if x['Weapon'] == n)
    if levels_ != ([1] if super_ else [1, 2, 3, 4, 5]): bad.append(f'{n}: levels {levels_}')
    for t, want in (('trip_weapons', True), ('trip_arm_signs', not super_), ('trip_arm_leaves', True), ('trip_arm_evolutions', not super_), ('trip_arm_merges', super_)):
        if want and n not in names(T.get(t, [])): bad.append(f'{n}: not in {t}.csv')
    if n not in members: bad.append(f'{n}: in no set')
    for kind in () if super_ else ('Card', 'Skill', 'Skill3'):
        if (kind, n) not in goal_for: bad.append(f'{n}: no challenge gives {kind}')
    if not super_ and not any(n in (m['Weapon1'], m['Weapon2']) for m in recipes.values()): bad.append(f'{n}: merges with nobody, so it can never learn its last trick')
    icon = re.sub(r'(?<!^)(?<![A-Z])(?=[A-Z])|(?<!^)(?=[A-Z][a-z])', '-', n).lower()
    if not (DATA.parent / 'art/screens/img/icons' / f'{icon}.png').exists(): bad.append(f'{n}: no picture {icon}.png')
for m in T.get('trip_arm_merges', []):
    for c in ('Weapon1', 'Weapon2'):
        if m[c] not in names(weapons): bad.append(f'{m["Name"]}: no weapon {m[c]}')
    for c in ('EffectNeeded', 'Effect2'):
        if m[c] not in names(effects) | {'None'}: bad.append(f'{m["Name"]}: no effect {m[c]}')
    if f'{m["Name"]}_On' not in names(T.get('trip_arm_effects', [])): bad.append(f'{m["Name"]}: no row that says its effect is on')
pairs = {}
for m in recipes.values():
    key = frozenset((m['Weapon1'], m['Weapon2']))
    if key in pairs: bad.append(f'{m["Name"]} and {pairs[key]} are made of the same two')
    pairs[key] = m['Name']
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
