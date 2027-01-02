#!/usr/bin/env python3
"""Resumable measurement runner and summary for List 4 Job 6 (cars on their ladders).

Usage:
  python3 harness/ladder_count.py run --driver regular --count 60 --steps 0,5,10 --cars Buggy,Motorcycle
  python3 harness/ladder_count.py summary [--driver regular]
"""
import argparse
import csv
import json
import os
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DEFAULT_OUT = os.path.join(HERE, 'counts', 'trip-4-6-car-ladders.jsonl')


def all_cars():
    with open(os.path.join(REPO, 'data', 'trip_cars.csv'), encoding='utf-8') as f:
        return [r['Name'] for r in csv.DictReader(f) if r.get('Name')]


def load_rows(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line.startswith('{'):
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def row_key(r):
    return (r.get('driver'), r.get('route'), r.get('level'), r.get('car'), int(r.get('step', -1)), int(r.get('seed', -1)))


def run_batch(args):
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    existing = {row_key(r) for r in load_rows(args.out)}
    cars = [c.strip() for c in args.cars.split(',') if c.strip()] if args.cars else all_cars()
    steps = [int(s.strip()) for s in args.steps.split(',') if s.strip()]
    play_bin = os.path.join(HERE, 'build', 'play')
    if not os.path.exists(play_bin):
        sys.exit(f'Missing {play_bin}. Build harness first.')

    tag = f'{args.driver}+tricks' if args.tricks else args.driver
    wanted_seeds = list(range(args.seed_from, args.seed_from + args.count))
    total_added = 0
    for car in cars:
        for step in steps:
            missing = [s for s in wanted_seeds if (tag, args.route, args.level, car, step, s) not in existing]
            if not missing:
                print(f'skip {tag} {car} step={step}: all {len(wanted_seeds)} seeds present', flush=True)
                continue
            # Group contiguous missing seeds into bounded chunks (<= args.chunk) so each subprocess stays short
            runs = []
            start = prev = missing[0]
            for s in missing[1:]:
                if s == prev + 1 and (prev - start + 1) < args.chunk:
                    prev = s
                else:
                    runs.append((start, prev - start + 1))
                    start = prev = s
            runs.append((start, prev - start + 1))

            for s0, n in runs:
                env = {
                    **os.environ,
                    'TRIP_LEVEL': args.level,
                    'TRIP_ROUTE': args.route,
                    'TRIP_CAR': car,
                    'TRIP_SEED_FROM': str(s0),
                    'HARNESS_AT_ONCE': str(args.at),
                }
                if args.tricks:
                    env['TRIP_TRICKS'] = '1'
                tag = f'{args.driver}+tricks' if args.tricks else args.driver
                cmd = [play_bin, 'trips', REPO, args.driver, str(n), '1340', f'CarStep={step}', 'DriverStep=0']
                added = 0
                wins = 0
                with subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1) as proc:
                    with open(args.out, 'a', encoding='utf-8') as out_f:
                        for line in proc.stdout:
                            if not line.startswith('{'):
                                continue
                            obj = json.loads(line)
                            obj['driver'] = tag
                            obj['route'] = args.route
                            obj['level'] = args.level
                            obj['car'] = car
                            obj['step'] = step
                            k = row_key(obj)
                            if k in existing:
                                continue
                            existing.add(k)
                            out_f.write(json.dumps(obj, separators=(',', ':')) + '\n')
                            out_f.flush()
                            added += 1
                            wins += 1 if obj.get('won') else 0
                    proc.wait()
                total_added += added
                print(f'{tag} {car:17s} step={step:2d} seeds={s0}..{s0+n-1}: +{added} rows (won {wins}/{added})', flush=True)
    print(f'Done. Added {total_added} rows to {args.out}', flush=True)


def print_summary(args):
    rows = load_rows(args.out)
    if args.driver:
        rows = [r for r in rows if r.get('driver') == args.driver]
    if args.route:
        rows = [r for r in rows if r.get('route') == args.route]
    if args.level:
        rows = [r for r in rows if r.get('level') == args.level]
    if not rows:
        print('No matching rows.')
        return

    by_cell = {}
    for r in rows:
        by_cell.setdefault((r['car'], int(r['step'])), []).append(r)

    cars = all_cars()
    print(f"\n=== Summary ({args.driver or 'all'}, {args.route or 'all'}, {args.level or 'all'}) — {len(rows)} rows ===")
    print(f"{'Car':18s} | {'Step 0':>12s} | {'Step 5':>12s} | {'Step 10':>12s} | {'d(10-0)':>8s} | {'S5 fire% (med)':>15s} | {'S10 fire% (med)':>15s} | {'Ranks% S5/S10':>13s} | Flags")
    print('-' * 135)
    for car in cars:
        def fmt_win(step):
            xs = by_cell.get((car, step), [])
            if not xs:
                return '-', None
            w = sum(1 for r in xs if r.get('won'))
            pct = 100.0 * w / len(xs)
            return f"{pct:5.1f}% ({w:2d}/{len(xs):2d})", pct

        s0_str, p0 = fmt_win(0)
        s5_str, p5 = fmt_win(5)
        s10_str, p10 = fmt_win(10)
        delta = f"{p10 - p0:+5.1f}pt" if (p0 is not None and p10 is not None) else '-'

        def rule_stat(step, key):
            xs = by_cell.get((car, step), [])
            if not xs and step == 5:
                xs = by_cell.get((car, 10), [])
            if not xs:
                return '-'
            vals = [int(r.get('went', {}).get(key, 0)) for r in xs]
            fired = 100.0 * sum(1 for v in vals if v > 0) / len(vals)
            med = statistics.median(vals)
            return f"{fired:5.0f}% ({med:5.1f})"

        def ranks_pct(step):
            xs = by_cell.get((car, step), [])
            if not xs:
                return '-'
            vals = [float(r.get('dealt', {}).get('Ranks', 0)) for r in xs]
            return f"{sum(vals)/len(vals):4.1f}%"

        flags = []
        for lbl, p in [('S0', p0), ('S5', p5), ('S10', p10)]:
            if p is not None and p < 40.0:
                flags.append(f'{lbl}<40')
            if p is not None and p > 80.0:
                flags.append(f'{lbl}>80')
        if p0 is not None and p10 is not None and (p10 - p0) > 20.0:
            flags.append('d>20')

        print(f"{car:18s} | {s0_str:>12s} | {s5_str:>12s} | {s10_str:>12s} | {delta:>8s} | {rule_stat(5, car+'5'):>15s} | {rule_stat(10, car+'10'):>15s} | {ranks_pct(5):>6s}/{ranks_pct(10):>6s} | {' '.join(flags)}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    r.add_argument('--driver', default='regular')
    r.add_argument('--route', default='CoastRoad')
    r.add_argument('--level', default='Medium')
    r.add_argument('--cars', default='')
    r.add_argument('--steps', default='0,5,10')
    r.add_argument('--seed-from', type=int, default=1)
    r.add_argument('--count', type=int, default=60)
    r.add_argument('--chunk', type=int, default=20)
    r.add_argument('--tricks', action='store_true')
    r.add_argument('--at', type=int, default=os.cpu_count() or 4)
    r.add_argument('--out', default=DEFAULT_OUT)

    s = sub.add_parser('summary')
    s.add_argument('--driver', default='')
    s.add_argument('--route', default='')
    s.add_argument('--level', default='')
    s.add_argument('--out', default=DEFAULT_OUT)

    args = p.parse_args()
    if args.cmd == 'run':
        run_batch(args)
    else:
        print_summary(args)


if __name__ == '__main__':
    main()
