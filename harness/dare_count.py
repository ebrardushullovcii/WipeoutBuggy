#!/usr/bin/env python3
"""Drives every dare a few times and says how often it's won, how far the others got and how long it took.

    python3 harness/dare_count.py [driver] [times] [dare ...]          driver: new, player (average), good. Nothing bought, nothing unlocked
"""
import csv, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
who, times, only = (sys.argv + ['player'])[1], (sys.argv + ['', '8'])[2] if len(sys.argv) > 2 else '8', sys.argv[3:]
for row in csv.DictReader(open(os.path.join(HERE, '../data/trip_dares.csv'), encoding='utf-8-sig')):
    if only and row['Name'] not in only: continue
    out = subprocess.run([os.path.join(HERE, 'build/play'), 'trips', os.path.join(HERE, '..'), who, times, '1200'], env={**os.environ, 'TRIP_DARE': row['Name']}, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout
    R = [json.loads(l) for l in out.splitlines() if l.startswith('{"dare"')]
    if not R: print(row['Name'], 'nothing came back'); continue
    print(f"{row['Needs']:>3} {row['Name']:18} won {sum(r['met'] for r in R):2} of {len(R)}, too late {sum(r['late'] for r in R)}, wrecked {sum(r['wrecked'] and not r['met'] for r in R)}, {sum(r['seconds'] for r in R) / len(R):4.0f} s, got to {sum(min(r['has'], 1) for r in R) / len(R):4.0%}", flush=True)
