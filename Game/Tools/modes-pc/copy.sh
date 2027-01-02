#!/bin/bash
# copy.sh <main folder> <its commit>, or copy.sh <content folder> --content: copies the art into this worktree and only reads the main folder. Run it inside a turn.
# It can be stopped and started again. Test-Modes.ps1 -From can't: a file cut off by a stop looks newer than its source, and robocopy /XO then skips it.
set -u; export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
S=$(cygpath -m "$1") V=${2:-}; C=$S/Game/Content; [ "$V" = --content ] && C=$S   # a plain folder with the art has no commit to check
M=$(cygpath -m "$(cd "$(dirname "$0")/../../.." && pwd)")
[ "$C" != "$M/Game/Content" ] && [ -s "$C/Maps/Coast.umap" ] || { echo "no other folder with art: $S"; exit 2; }
is() { [ "$V" = --content ] && return 0; case $(git -C "$S" rev-parse HEAD) in "$V"*) return 0;; esac; return 1; }
is || { echo "the main folder is not at $V"; exit 3; }
robocopy "$(cygpath -w "$C")" "$(cygpath -w "$M/Game/Content")" /E /XO /XJ /MT:2 /R:1 /W:1 /NFL /NDL /NJH /NP; r=$?; [ $r -lt 8 ] || { echo "robocopy $r"; exit 4; }
L=$(dirname "$C")/ArtCache/map/layout.json
if [ -e "$L" ]; then mkdir -p "$M/Game/ArtCache/map" && cp -p "$L" "$M/Game/ArtCache/map/" || exit 5; fi
# Files from Git stay as this commit has them. Everything else has to match its source.
python - "$C" "$M" <<'P' || exit 6
import os, shutil, subprocess, sys
s, m = sys.argv[1:]; d = m + '/Game/Content'
own = set(subprocess.run(['git', '-C', m, 'ls-files', '-z', 'Game/Content'], capture_output=True, check=True).stdout.decode().split('\0'))
def same(a, b):
    if not os.path.exists(b): return False
    x, y = os.stat(a), os.stat(b)
    return x.st_size == y.st_size and abs(x.st_mtime - y.st_mtime) < 3
n = again = size = bad = 0
for r, _, fs in os.walk(s):
    for f in fs:
        a = os.path.join(r, f); rel = os.path.relpath(a, s).replace('\\', '/'); b = d + '/' + rel
        if 'Game/Content/' + rel in own: continue
        n += 1; size += os.stat(a).st_size
        if not same(a, b):
            os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b); again += 1
            if not same(a, b): bad += 1; print('differs', rel)
print(f'{n} files, {size / 2**30:.1f} GB, {again} copied again, {bad} bad')
sys.exit(bad > 0 or n == 0)
P
is || { echo "the main folder changed while copying"; exit 7; }
echo "COPY GOOD"
