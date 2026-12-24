"""Prints the results of race tests: python race_report.py [tag ...]. Several tags are added up."""
import collections, json, os, statistics as st, sys
here = os.path.dirname(os.path.abspath(__file__))
track = next((a[8:] for a in sys.argv if a.startswith('--track=')), 'SaltRush')
tags = [a for a in sys.argv[1:] if not a.startswith('--')] or ['last']
races = []
for t in tags: races += json.load(open(os.path.join(here, '..', 'Saved', 'RaceTests', t + '.json'), encoding='utf8'))['races']
who = collections.defaultdict(lambda: collections.defaultdict(list)); troubles = collections.Counter()
for i, r in enumerate(races):
    done = [x for x in r['racers'] if x['time']]
    me = next((x for x in r['racers'] if x['name'] == 'You'), None)
    if len(races) <= 12:
        print(f"race {i + 1}: " + ' '.join(f"{x['name']}{'' if x['time'] else '*'}" for x in r['racers']) + f"  winner {done[0]['time'] if done else 0:.1f} s" + (f"  you {me['place']}. {me['time']:.1f} s, {r['score']} points, places {r['places']}" if me else '') + f"  spread {[round(s) for s in r['spread']]}")
    for x in r['racers']:
        for k in ('place', 'overtakes', 'falls', 'stuck', 'wipeouts', 'hits', 'taken', 'cuts'): who[x['name']][k].append(x[k])
        if x['time']: who[x['name']]['time'].append(x['time'])
        for t in x['troubles']: troubles[t.split(' m')[0].rsplit(' ', 1)[0] + ' ' + str(round(float(t.split(' at ')[1].split(' ')[0]) / 25) * 25) + ' m'] += 1
print(f"\n{'':8}{'place':>6}{'wins':>5}{'time':>7}{'pass':>6}{'falls':>6}{'stuck':>6}{'wiped':>6}{'hits':>6}{'taken':>6}{'cuts':>5}   per race")
for n, w in sorted(who.items(), key=lambda k: st.mean(k[1]['place'])):
    a = lambda k: st.mean(w[k]) if w[k] else 0
    print(f"{n:8}{a('place'):6.1f}{sum(p == 1 for p in w['place']):5}{a('time'):7.1f}{a('overtakes'):6.1f}{a('falls'):6.1f}{a('stuck'):6.2f}{a('wipeouts'):6.1f}{a('hits'):6.1f}{a('taken'):6.1f}{a('cuts'):5.1f}")
if 'You' in who:
    p = who['You']['place']; print(f"\nYou won {sum(x == 1 for x in p)} of {len(p)} ({100 * sum(x == 1 for x in p) / len(p):.0f}%), top three {100 * sum(x <= 3 for x in p) / len(p):.0f}%. Someone within 30 m {100 * st.mean(r['company'] for r in races):.0f}% of the time. Average score {st.mean(r['score'] for r in races):.0f}, garage points {st.mean(r['garage'] for r in races):.0f}")
print(f"Lead changes per race {st.mean(r['lead_changes'] for r in races):.1f}")
if any(r.get('attacks') for r in races):
    sums = lambda k: sum((collections.Counter(r.get(k, {})) for r in races), collections.Counter()); on, hit = sums('attacks'), sums('attack_hits')
    print(f"Rivals went after you {sum(on.values()) / len(races):.1f} times a race and hit you {sum(hit.values()) / len(races):.1f} times: " + ', '.join(f'{k} {on[k]} ({hit[k]} hits)' for k in on)
          + f". Took you out {st.mean(r['taken_out'] for r in races):.1f} times a race")
    print(f"Speed next to your usual one: ahead of you {100 * st.mean(r['speed_ahead'] for r in races):.0f}%, behind you {100 * st.mean(r['speed_behind'] for r in races):.0f}%")
if troubles: print('Trouble spots: ' + ', '.join(f'{t} x{c}' for t, c in troubles.most_common(12)))
import csv
air = []
for t in tags:
    f = os.path.join(here, '..', 'Saved', 'RaceTests', t + '_air.csv')
    if os.path.exists(f): air += [r for r in csv.DictReader(open(f, encoding='utf8')) if r['hit'] == '0']
layout = os.path.join(here, '..', 'ArtCache', 'race_' + track, 'layout.json')
CRESTS = json.load(open(layout, encoding='utf8'))['route'].get('crests', []) if os.path.exists(layout) else []
spot = collections.defaultdict(list)
for r in air if CRESTS else []:
    c = min(CRESTS, key=lambda c: abs(c + 2 - float(r['from'])))
    if abs(c + 2 - float(r['from'])) < 15: spot[c].append(r)
if spot:
    print('\nCrests, flights longer than 0.35 s without a hit before:  station  flights  air  speed  drift sideways  landed off the 20 m road  fell')
    for c, v in sorted(spot.items()):
        f = lambda k: [float(r[k]) for r in v]
        side = [abs(b - a) for a, b in zip(f('u0'), f('u1'))]
        print(f"  {c:5}{len(v):8}{st.mean(f('air')):7.2f}{st.mean(f('speed')) * 3.6:6.0f}{st.mean(side):7.1f} (most {max(side):.1f}){sum(abs(u) > h for u, h in zip(f('u1'), f('half'))):8}{sum(r['fell'] == '1' for r in v):6}")
split = collections.defaultdict(lambda: collections.defaultdict(list))
for r in races:
    for x in r['racers']:
        t = x.get('splits', [])
        for i in range(len(t) - 1): split['you' if x['name'] == 'You' else 'rivals'][i].append(t[i + 1] - t[i])
if split['you'] and split['rivals']:
    print('\nSeconds per 100 m (you / rivals, + is lost): ' + '  '.join(f"{i * 100}: {st.median(v):.1f}/{st.median(split['rivals'][i]):.1f} {st.median(v) - st.median(split['rivals'][i]):+.1f}" for i, v in sorted(split['you'].items()) if split['rivals'][i]))
