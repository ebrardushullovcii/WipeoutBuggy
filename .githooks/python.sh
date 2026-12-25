#!/bin/sh
# Prefer Blender's bundled Python for packed models. Its version changes on upgrades.
try_python() {
  interpreter=$1
  shift
  command -v "$interpreter" >/dev/null 2>&1 || return
  "$interpreter" -c 'import sys; sys.exit(sys.version_info < (3, 6))' </dev/null 2>/dev/null || return
  exec "$interpreter" -B "$@"
}

if [ -n "$BLENDER_PYTHON" ]; then try_python "$BLENDER_PYTHON" "$@"; fi
if [ -n "$PROGRAMFILES" ]; then
  for p in "$PROGRAMFILES"/"Blender Foundation"/Blender*/*/python/bin/python.exe; do
    try_python "$p" "$@"
  done
elif [ "$(uname -s)" = Darwin ]; then
  apps=$(osascript -e 'POSIX path of (path to applications folder from local domain)' </dev/null 2>/dev/null)
  if [ -n "$apps" ]; then
    for p in "$apps"/Blender*.app/Contents/Resources/*/python/bin/python3*; do
      try_python "$p" "$@"
    done
  fi
fi
for p in python3 python py; do try_python "$p" "$@"; done
echo "Install Python 3 or set BLENDER_PYTHON to the Python bundled with Blender." >&2
exit 1
