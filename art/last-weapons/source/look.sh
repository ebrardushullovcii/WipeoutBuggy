#!/bin/zsh
# look.sh weapon columns views... : puts all views side by side, then draws them as one quick picture, work/look_<weapon>.png
cd "${0:A:h}"; w=$1; ./run.sh look.py $@ | grep -v Saved && ./run.sh draft.py look_$w ${PCT:-60} ${SPP:-6}
