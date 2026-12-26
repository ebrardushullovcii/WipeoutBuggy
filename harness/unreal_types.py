"""Asks the real Unreal for the types in engine/UnrealTypeRows.h.

The harness build holds the small engine against those rows (engine/UnrealTypes.cpp). This is how the rows get their letters,
for new rows and for a new Unreal. It needs an Unreal that builds the game with clang, which the Linux build in the cloud does.

  python3 harness/unreal_types.py probe
      writes Game/Source/WipeoutBuggy/ZzUnrealTypes.cpp. It can't be built on purpose: each row gives one error that names its type.
  build the game once, with -ferror-limit=0 for the compiler, and keep what the build prints
  python3 harness/unreal_types.py read <what the build printed>
      writes Unreal's letters into the rows, says what changed and takes the probe away again
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = HERE / "engine" / "UnrealTypes.h"
ROWS = HERE / "engine" / "UnrealTypeRows.h"
PROBE = HERE.parent / "Game" / "Source" / "WipeoutBuggy" / "ZzUnrealTypes.cpp"

ROW = re.compile(r"^ROW\((.), (.*)\)$")
ANSWER = re.compile(r"UnrealTypeRows\.h:(\d+):\d+: error: [^\n]*'TUnrealTypeIs<('.'|\d+)>'")


def probe_text(header, rows):
    """The file for the real Unreal: the shared header, then the rows under their own file name and line numbers."""
    header = "\n".join(line for line in header.splitlines() if line.strip() != "#pragma once")
    return "\n".join([
        "// Written by harness/unreal_types.py and never for the repo. It can't be built on purpose: every row is one error that names its type.",
        '#pragma clang diagnostic ignored "-Wshadow"',
        header,
        "template <int Letter> struct TUnrealTypeIs;",
        "template <class Dep> void UnrealTypesAsked(UNREAL_TYPE_ARGS)",
        "{",
        "\tUNREAL_TYPE_NAMES",
        "#define ROW(Letter, ...) if constexpr (requires { __VA_ARGS__; }) { (void)sizeof(TUnrealTypeIs<UnrealTypeLetter<decltype(__VA_ARGS__)>()>); } \\",
        "\telse { (void)sizeof(TUnrealTypeIs<'-' + 0 * int(sizeof(Dep))>); }",
        '#line 1 "UnrealTypeRows.h"',
        rows.rstrip("\n"),
        "#undef ROW",
        "}",
        "void UnrealTypesAskedOnce() { UNREAL_TYPE_CALL(UnrealTypesAsked); }",
        "",
    ])


def answers(log):
    """Row line number -> the letters the build named for it. More than one letter for a row means the log can't be trusted."""
    found = {}
    for line, letter in ANSWER.findall(log):
        found.setdefault(int(line), set()).add(letter[1] if letter.startswith("'") else chr(int(letter)))
    return found


def rewrite(rows, found):
    """The rows with Unreal's letters, the rows that changed, the rows nobody answered and the rows with two answers."""
    out, changed, silent, unclear = [], [], [], []
    for number, line in enumerate(rows.splitlines(), 1):
        row = ROW.match(line)
        if row:
            letters = found.get(number, set())
            if len(letters) > 1:
                unclear.append(row.group(2))
            elif not letters:
                silent.append(row.group(2))
            elif letters != {row.group(1)}:
                letter = next(iter(letters))
                changed.append((row.group(1), letter, row.group(2)))
                line = "ROW(%s, %s)" % (letter, row.group(2))
        out.append(line)
    return "\n".join(out) + "\n", changed, silent, unclear


def main(args):
    if args[:1] == ["probe"] and len(args) == 1:
        PROBE.write_text(probe_text(HEADER.read_text(), ROWS.read_text()))
        print("Wrote %s. Build the game once with -ferror-limit=0, then: python3 harness/unreal_types.py read <what the build printed>" % PROBE)
        return 0
    if args[:1] == ["read"] and len(args) == 2:
        text, changed, silent, unclear = rewrite(ROWS.read_text(), answers(Path(args[1]).read_text(errors="replace")))
        for was, now, row in changed:
            print("%s -> %s  %s" % (was, now, row))
        for row in unclear:
            print("two answers: %s" % row)
        for row in silent:
            print("no answer: %s" % row)
        total = sum(1 for line in text.splitlines() if ROW.match(line))
        print("%d rows, %d changed, %d without an answer, %d with two answers" % (total, len(changed), len(silent), len(unclear)))
        if silent or unclear:
            print("Nothing written. A row without an answer usually means the build stopped early: was -ferror-limit=0 given, and is the probe from these rows?")
            return 1
        ROWS.write_text(text)
        PROBE.unlink(missing_ok=True)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
