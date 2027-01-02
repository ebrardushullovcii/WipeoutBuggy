#!/usr/bin/env python3
"""Runs Road Trip dares in short resumable batches with people drivers and reports results against target bands.

Examples:
    python3 harness/dare_batch.py run --driver regular --times 12 --out harness/counts/trip-4-4-dares.jsonl --batch 0/5
    python3 harness/dare_batch.py run --driver regular --times 12 --out harness/counts/trip-4-4-dares.jsonl --tag proposed --repo /tmp/trip44-proposed --dares BumperCars StuckPedal
    python3 harness/dare_batch.py report --in harness/counts/trip-4-4-dares.jsonl
"""
import argparse, csv, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..'))

# Target win-rate bands (fraction) for the `regular` driver by `Needs` tier.
GOAL_BANDS = {
    0:  (0.60, 0.90),
    3:  (0.50, 0.80),
    7:  (0.35, 0.65),
    12: (0.25, 0.50),
    18: (0.15, 0.35),
    30: (0.00, 0.12),  # "the last one about 5%"
}


def load_dares(repo):
    path = os.path.join(repo, 'data', 'trip_dares.csv')
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def load_existing(path):
    done = {}
    if not os.path.exists(path):
        return done
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            key = (rec.get('tag', 'baseline'), rec['driver'], rec.get('style', ''), rec['dare'])
            done[key] = rec
    return done


def cmd_run(args):
    repo = os.path.abspath(args.repo)
    dares = load_dares(repo)
    if args.dares:
        wanted = set(args.dares)
        dares = [r for r in dares if r['Name'] in wanted]
    elif args.batch:
        idx_s, total_s = args.batch.split('/')
        idx, total = int(idx_s), int(total_s)
        size = (len(dares) + total - 1) // total
        dares = dares[idx * size : (idx + 1) * size]

    existing = {} if args.force else load_existing(args.out)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    play_bin = os.path.join(HERE, 'build', 'play')
    at_once = str(args.at_once or (os.cpu_count() or 4))

    t_all = time.monotonic()
    ran = 0
    for row in dares:
        name = row['Name']
        needs = int(row['Needs'])
        key = (args.tag, args.driver, args.style, name)
        if key in existing and existing[key].get('times', 0) >= args.times:
            r = existing[key]
            print(f"[skip] {needs:>3} {name:18} won {r['won']:2} of {r['times']}", flush=True)
            continue

        env = {**os.environ, 'TRIP_DARE': name, 'HARNESS_AT_ONCE': at_once}
        if args.style:
            env['TRIP_STYLE'] = args.style
        else:
            env.pop('TRIP_STYLE', None)

        t0 = time.monotonic()
        proc = subprocess.run(
            [play_bin, 'trips', repo, args.driver, str(args.times), '1200'],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
        )
        dt = time.monotonic() - t0
        rows = [json.loads(l) for l in proc.stdout.splitlines() if l.startswith('{"dare"')]
        if not rows:
            print(f"{needs:>3} {name:18} ERROR: nothing came back (rc={proc.returncode})", flush=True)
            sys.exit(1)

        won = sum(r['met'] for r in rows)
        late = sum(r['late'] for r in rows)
        wrecked = sum(1 for r in rows if r['wrecked'] and not r['met'])
        avg_sec = sum(r['seconds'] for r in rows) / len(rows)
        avg_has = sum(min(r['has'], 1.0) for r in rows) / len(rows)

        rec = {
            'tag': args.tag,
            'driver': args.driver,
            'style': args.style,
            'dare': name,
            'needs': needs,
            'route': row['Route'],
            'level': row['Level'],
            'car': row['Car'],
            'count': row['Count'],
            'amount': row['Amount'],
            'limit': row['Limit'],
            'times': len(rows),
            'won': won,
            'late': late,
            'wrecked': wrecked,
            'avg_seconds': round(avg_sec, 1),
            'avg_has': round(avg_has, 4),
            'wall_s': round(dt, 1),
            'runs': rows,
        }
        with open(args.out, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, separators=(',', ':')) + '\n')
        ran += 1
        print(
            f"{needs:>3} {name:18} won {won:2} of {len(rows)}, too late {late}, wrecked {wrecked}, "
            f"{avg_sec:4.0f} s, got to {avg_has:4.0%}  ({dt:.1f}s)",
            flush=True
        )
    print(f"Batch done: ran {ran} dares in {time.monotonic() - t_all:.1f}s", flush=True)


def status_for(needs, rate):
    lo, hi = GOAL_BANDS.get(needs, (0.0, 1.0))
    if rate < lo - 1e-9:
        return 'LOW'
    if rate > hi + 1e-9:
        return 'HIGH'
    return 'OK'


def cmd_report(args):
    dares = load_dares(REPO)
    data = {}
    with open(args.input, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            data[(r.get('tag', 'baseline'), r['driver'], r.get('style', ''), r['dare'])] = r

    tag = args.tag
    print(f"| Needs | Dare | Goal (reg) | regular | evening | fan | Status | regular detail |")
    print(f"|---:|---|---|---|---|---|---|---|")
    counts = {'OK': 0, 'LOW': 0, 'HIGH': 0, 'MISS': 0}
    for row in dares:
        name = row['Name']
        needs = int(row['Needs'])
        lo, hi = GOAL_BANDS.get(needs, (0.0, 1.0))
        goal_s = f"~5%" if needs == 30 else f"{int(lo*100)}-{int(hi*100)}%"
        cells = []
        reg_r = None
        for drv in ('regular', 'evening', 'fan'):
            r = data.get((tag, drv, '', name))
            if drv == 'regular':
                reg_r = r
            if r:
                pct = 100.0 * r['won'] / r['times']
                cells.append(f"{r['won']}/{r['times']} ({pct:.0f}%)")
            else:
                cells.append('-')
        if reg_r:
            st = status_for(needs, reg_r['won'] / reg_r['times'])
            counts[st] += 1
            det = f"late {reg_r['late']}, wreck {reg_r['wrecked']}, {reg_r['avg_seconds']:.0f}s, {reg_r['avg_has']*100:.0f}%"
        else:
            st = 'MISS'
            counts[st] += 1
            det = '-'
        print(f"| {needs} | `{name}` | {goal_s} | {cells[0]} | {cells[1]} | {cells[2]} | {st} | {det} |")
    print(f"\nSummary ({tag}): OK={counts['OK']} LOW={counts['LOW']} HIGH={counts['HIGH']} MISS={counts['MISS']}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    r.add_argument('--driver', default='regular')
    r.add_argument('--times', type=int, default=12)
    r.add_argument('--out', required=True)
    r.add_argument('--tag', default='baseline')
    r.add_argument('--style', default='')
    r.add_argument('--repo', default=REPO)
    r.add_argument('--batch', default='')
    r.add_argument('--dares', nargs='*')
    r.add_argument('--at-once', type=int, default=0)
    r.add_argument('--force', action='store_true')

    rep = sub.add_parser('report')
    rep.add_argument('--in', dest='input', required=True)
    rep.add_argument('--tag', default='baseline')

    args = p.parse_args()
    if args.cmd == 'run':
        cmd_run(args)
    else:
        cmd_report(args)


if __name__ == '__main__':
    main()
