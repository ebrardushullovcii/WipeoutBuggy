"""Prints the results of a test drive: python drive_report.py [tag]"""
import json, os, sys
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Saved', 'DriveTests', (sys.argv[1] if len(sys.argv) > 1 else 'last') + '.json')
for r in json.load(open(f))['runs']:
    print(f"{r['name']:18} {r['result']:11} {r['time']:5.1f}s {r['travelled']:4.0f}m top {r['max_speed']:4.1f} slow {r['slow_time']:4.1f}s reset {r['recoveries']} tilt {r['most_tilted']:5.2f} drift {r['drift_time']:3.1f}s/{r['max_slip']:2.0f}° boost {r['boost_time']:3.1f}s left {r['boost_left']:.2f} stood {r.get('stands', 0)} hops {r.get('hops', 0)} rolled {r.get('rollovers', 0)} lean {r.get('most_lean', 0):.0f}° cam {r.get('camera_jumps', 0)} jumps, {r.get('camera_inside', 0)} inside, worst {r.get('camera_worst_cm', 0):.0f} cm" + (f", nearest {r['camera_nearest'].split(' at ')[0]}" if r.get('camera_nearest') else '') + (f" | {r['weaves']} swings, straight after {r.get('weave_straight', 0):.2f} s, 30° on the other side after {r['weave_seconds']:.2f} s, worst {r['weave_worst']:.2f}, never below {r['weave_slowest']:.1f} m/s" if 'weaves' in r else ''))
    for t in r.get('troubles', []): print('     !', t)
    for j in r['jumps']:
        if j['air'] < .35: continue
        print(f"     {j['takeoff'][0]:7.1f},{j['takeoff'][1]:6.1f} -> {j['landing'][0]:6.1f},{j['landing'][1]:6.1f}  {j['speed']:4.1f} m/s  {j['distance']:4.1f} m  up {j['rise']:4.1f}  {j['air']:.2f}s  hit {j['impact']:4.1f}  flips {j['flips']:5.2f} spins {j['spins']:5.2f} {'clean' if j['clean'] else 'CRASH'} +{j['earned']:.2f}  after {j.get('speed_after', -1):4.1f} up {j.get('up_after', -1):.2f}")
