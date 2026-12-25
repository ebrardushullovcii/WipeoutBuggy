"""Reads what "harness.py run --json" wrote and fails when a round broke, got stuck or missed a piece of art.

python3 harness/check_rounds.py first-look.json [more.json ...]

GitHub's check uses it after every scenario it plays.
"""
import json
import sys


def problems_in(path):
    found = []
    data = json.load(open(path, encoding="utf-8"))
    if not data:
        return [f"{path}: empty results"]
    for title, variants in data.items():
        if not variants:
            found.append(f"{path}: {title} has no variants")
        for v in variants:
            name = f"{title} / {v['name']}"
            rounds = v.get("rounds", 0)
            broken = v.get("broken", 0)
            stuck = (v.get("ends") or {}).get("stuck", 0)
            notes = v.get("notes") or {}
            if rounds <= 0:
                found.append(f"{name}: 0 completed rounds")
            if broken > 0:
                found.append(f"{name}: {broken} broken/crashed rounds (notes={notes})")
            if stuck > 0:
                found.append(f"{name}: {stuck} stuck rounds (notes={notes})")
            for note_text in notes:
                if "missing-asset:" in str(note_text):
                    found.append(f"{name}: {note_text}")
            print(f"OK? {name}: rounds={rounds}, broken={broken}, stuck={stuck}")
    return found


def main(paths):
    if not paths:
        sys.exit(__doc__)
    problems = [p for path in paths for p in problems_in(path)]
    if problems:
        print("\nFAILURES:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        sys.exit(1)
    print("\nAll scenario rounds finished cleanly with no crashes or errors.")


if __name__ == "__main__":
    main(sys.argv[1:])
