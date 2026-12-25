"""Check new commits and file versions, including ones no longer at the tip."""
import os
import subprocess
import sys
import types


def git(*args):
    return subprocess.check_output(['git', *args])


def rules():
    path = 'art/privacy.py'
    if os.path.isfile(path):
        with open(path, 'rb') as f: code = f.read()
    else:
        code = git('cat-file', 'blob', ':' + path)
    privacy = types.ModuleType('privacy')
    exec(compile(code, path, 'exec'), privacy.__dict__)
    return privacy


def changes(commit, parents):
    # Include merge resolutions. A rename can put a previously public blob into notes/.
    revs = [parents[0], commit] if parents else [commit]
    raw = git('diff-tree', '--root', '-r', '--no-renames', '--no-commit-id',
              '--diff-filter=AMT', '-z', *revs)
    items = iter(raw.split(b'\0')[:-1])
    for header in items:
        path = next(items)
        _, mode, _, oid, _ = header.split()
        if mode != b'160000':  # submodule
            yield oid.decode(), path.decode('utf8', 'surrogateescape')


def main(remote, updates):
    tips, old = set(), set()
    for line in updates:
        _, tip, _, previous = line.split()
        if not tip.strip('0'): continue  # deletion
        tips.add(tip)
        if previous.strip('0'): old.add(previous)
    if not tips: return 0

    privacy = rules()
    bad, seen = [], set()
    for tip in tips:
        if git('cat-file', '-t', tip).strip() == b'tag' and privacy.leaks(git('cat-file', 'tag', tip)):
            bad.append(f'private tag metadata: {tip[:10]}')
        git('rev-parse', '--verify', tip + '^{commit}')  # refuse uncheckable tree or blob tags

    # A new branch has no previous SHA. Exclude the destination's existing branches,
    # never a different remote that may be private. A forced update may have no local old tip.
    known = [oid for oid in old if subprocess.call(['git', 'cat-file', '-e', oid]) == 0]
    commits = git('rev-list', '--parents', *tips, '--not', *known, '--remotes=' + remote).splitlines()
    for line in commits:
        commit, *parents = line.decode().split()
        if privacy.leaks(git('cat-file', 'commit', commit)):
            bad.append(f'private author, committer or message: {commit[:10]}')
        for oid, path in changes(commit, parents):
            if (oid, path) in seen: continue
            seen.add((oid, path))
            for problem in privacy.problems(path, git('cat-file', 'blob', oid)):
                bad.append(f'{commit[:10]}: {problem}')

    print(f'Commits checked: {len(commits)}, file versions: {len(seen)}, problems: {len(bad)}')
    if bad:
        print('This repo is public. Fix the affected commits before pushing:')
        print('\n'.join(bad[:40]))
        return 1
    return 0


if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else 'origin', sys.stdin))
    except Exception as e: sys.exit(f'Privacy check failed. Nothing pushed: {e}')
