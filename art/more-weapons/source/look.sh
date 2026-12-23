#!/bin/zsh
# look.sh weapon columns views... : one Blender run, one contact sheet in work/s.png
cd "${0:A:h}"; w=$1; c=$2; shift 2; setopt nullglob; rm -f ../work/${w}_[0-9][0-9].png; ./run.sh look.py $w $@ | grep -v Saved; ${PY:-/tmp/mwvenv/bin/python} sheet.py ../work/s.png $c ../work/${w}_[0-9][0-9].png
