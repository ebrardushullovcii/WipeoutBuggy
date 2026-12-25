"""Check new commits and file versions, including ones no longer at the tip."""
import subprocess
import sys
import types


def git(*args, **kwargs):
    return subprocess.check_output(['git', *args], **kwargs)


def rules():
    # Run the local indexed checker, never code from arbitrary pushed revisions.
    path = 'art/privacy.py'
    code = git('cat-file', 'blob', ':' + path)
    privacy = types.ModuleType('privacy')
    exec(compile(code, path, 'exec'), privacy.__dict__)
    return privacy


def changes(commit, parents):
    # A combined diff omits paths inherited unchanged from any parent. Treat renames
    # as additions so moving a public blob into notes/ is still caught.
    options = ['-c'] if len(parents) > 1 else ['--root']
    raw = git('diff-tree', *options, '-r', '--no-renames', '--no-commit-id', '-z', commit)
    items = iter(raw.split(b'\0')[:-1])
    for header in items:
        path = next(items)
        # One mode and object per parent, then the result in each group.
        fields = header.split()
        mode, oid = fields[max(1, len(parents))], fields[-2]
        if mode not in (b'000000', b'160000'):  # deletion or submodule
            yield oid.decode(), path.decode('utf8', 'surrogateescape')


def outgoing(url, tips, old):
    # Tracking refs may be stale or belong to a former destination. If the lookup
    # fails, only the previous IDs advertised to this push are safe to exclude.
    refs = subprocess.run(['git', 'ls-remote', '--refs', '--', url],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if refs.returncode == 0:
        old.update(line.split(b'\t')[0].decode('ascii') for line in refs.stdout.splitlines())
    elif not old:
        sys.exit('Cannot verify the destination refs. Nothing pushed.')

    # The destination can advertise many refs, including objects we don't have.
    # Batch both operations on stdin to stay within command line limits.
    queries = ''.join(oid + '^{commit}\n' for oid in old).encode()
    known = git('cat-file', '--batch-check', input=queries).splitlines()
    exclude = b''.join(b'^' + line.split()[0] + b'\n' for line in known if b' commit ' in line)
    return git('rev-list', '--parents', *tips, '--stdin', input=exclude).splitlines()


def main(url, updates):
    tips, old = set(), set()
    for line in updates:
        _, tip, _, previous = line.split()
        if not tip.strip('0'): continue  # deletion
        tips.add(tip)
        if previous.strip('0'): old.add(previous)
    if not tips: return 0

    for tip in tips:
        git('rev-parse', '--verify', tip + '^{commit}')  # refuse uncheckable tree or blob tags

    commits = outgoing(url, tips, old)
    # Check each outgoing tree, including a deletion followed by a restoration.
    trees = tips | {line.split()[0].decode() for line in commits}
    queries = ''.join(tree + ':art/privacy.py\n' for tree in trees).encode()
    kinds = git('cat-file', '--batch-check=%(objecttype)', input=queries).splitlines()
    if len(kinds) != len(trees) or any(kind != b'blob' for kind in kinds):
        sys.exit('Cannot push a commit without art/privacy.py')

    privacy = rules()
    bad, seen = [], set()
    for tip in tips:
        if git('cat-file', '-t', tip).strip() == b'tag' and privacy.leaks(git('cat-file', 'tag', tip)):
            bad.append(f'private tag metadata: {tip[:10]}')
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
