"""The list of problems: everything somebody wrote down with F3, and every rule that broke. See docs/play-log.md.

  python problems.py                          what is still open
  python problems.py --all                    also what is fixed
  python problems.py show 2026-12-23_191405   everything about one, and where its picture and its moment are
  python problems.py done 2026-12-23_191405 "fixed in abc1234"
  --folder <folder>                           another folder, like Game/Saved/Problems for robots
"""
import argparse, glob, json, os, sys
from play_report import default_folder

def find(folder, name):
    path = os.path.join(folder, name, 'problem.json')
    if not os.path.exists(path): sys.exit(f'There is no problem called {name} in {folder}')
    return path

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('do', nargs='?', choices=['list', 'show', 'done'], default='list'); p.add_argument('name', nargs='?'); p.add_argument('how', nargs='?', default='done')
    p.add_argument('--all', action='store_true'); p.add_argument('--folder', default=default_folder('Problems'))
    a = p.parse_args()
    if a.do == 'list':
        n = 0
        for path in sorted(glob.glob(os.path.join(a.folder, '*', 'problem.json'))):
            o = json.load(open(path, encoding='utf8'))
            if o.get('fixed') and not a.all: continue
            n += 1
            where = o.get('race') or o.get('level', '')
            if 'map' in o: where = f"{o['map']} wave {o.get('wave', '?')}, {o.get('surfers', '?')} surfers"
            print(f"{os.path.basename(os.path.dirname(path))}  {o.get('kind', 'Problem')}: {o.get('words') or '(no words)'}  [{where}, at {o.get('x', 0):.0f}, {o.get('y', 0):.0f}, version {o.get('version', '?')}]" + (f"  FIXED: {o['fixed']}" if o.get('fixed') else ''))
        print(n, 'problems')
    elif not a.name: sys.exit('Which one?')
    else:
        path = find(a.folder, a.name)
        o = json.load(open(path, encoding='utf8'))
        if a.do == 'done':
            o['fixed'] = a.how
            with open(path, 'w', encoding='utf8') as f: json.dump(o, f, ensure_ascii=False, indent=1)
            print('Marked as fixed:', a.how)
        else:
            for k, v in o.items(): print(f'{k}: {json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v}')
            print('folder:', os.path.dirname(path))
