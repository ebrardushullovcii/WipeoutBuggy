"""first_quality.py <Settings.json>: what the first start left there, in one line. Exit code 1 when there is nothing."""
import json, sys

try:
    first = json.load(open(sys.argv[1], encoding='utf-8-sig')).get('firstQuality')
except Exception as e:
    print("can't be read, " + type(e).__name__)
    sys.exit(1)
if not first:
    print('has no firstQuality')
    sys.exit(1)
print(', '.join(f'{k} {first[k]}' for k in ('qual', 'rend', 'card', 'processor', 'cardMemoryMB', 'screen', 'allOfDirectX12') if k in first))
