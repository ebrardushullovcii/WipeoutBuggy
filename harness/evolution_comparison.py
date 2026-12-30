"""Compare evolved weapons alone and with the same effect, over paired Coast starts."""
import argparse
import concurrent.futures
import os
import statistics

from smoke_check import harness, load_ready, run_job, weapon_scenario


def cases(maps, seeds):
    for row in load_ready('weapon_evolutions.csv'):
        weapon = row['Name']
        # Level 6 selects the trick without requiring its key. The two effects
        # being measured can themselves be keys, so keep them out of the control.
        for effect, level in [('none', 0), ('MoreAtOnce', 3), ('LongerLasting', 3)]:
            extra = [f'weapon: {weapon} 6']
            if level:
                extra.append(f'effect: {effect} {level}')
            if weapon in ('LightningLink', 'RoofTower'):
                extra.extend(['tower: MaxVolume 0/0 on square 11', 'tower: MaxVolume 0/0 on square 12'])
            label = f'{weapon}_{effect}'
            text = weapon_scenario(label, extra, 30, seconds=120, waves='6-12', dense=False)
            for seed in range(1, seeds + 1):
                yield label, text, seed, maps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-n', type=int, default=3, help='paired seeds')
    args = parser.parse_args()
    scores = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for label, row in pool.map(run_job, cases(harness.maps(), args.n)):
            weapon, effect = label.split('_')
            if row.get('result') in ('crashed', 'stuck', "couldn't start") or not row.get('seconds'):
                raise RuntimeError((label, row.get('result'), row.get('notes')))
            damage = (row.get('damage_by') or {}).get(weapon, 0)
            scores.setdefault(weapon, {}).setdefault(effect, []).append(damage / row['seconds'])
    print(f"Coast medium waves 6-12, {args.n} seeds, 120 seconds each, own damage per elapsed second")
    print("Evolution                 Alone   More 3   Longer 3")
    for name, player in sorted(scores.items()):
        print(f"{name:24} " + ' '.join(f'{statistics.mean(player[key]):8.2f}' for key in ('none', 'MoreAtOnce', 'LongerLasting')))


if __name__ == '__main__':
    main()
