#!/usr/bin/env bash
# Prints every file with rules of the tower defense: all that need nothing of Unreal. For build lines, so that nobody keeps a list.
cd "$(dirname "$0")/../.."
grep -LE '#include "([A-SU-Z]|Tide(Board|Art|World|Crew|Marks|Land|Looks|IslandShow|Lens|Sound)\.h|Tune|Tower)' Game/Source/WipeoutBuggy/Tide*.cpp
