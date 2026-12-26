"""The table of Unreal's types (engine/UnrealTypeRows.h) and the tool that fills it (unreal_types.py)."""
import unittest

import unreal_types as ut

LETTERS = set("fdbiluUcvVWw3RrQqTCKB45M?-")


class UnrealTypes(unittest.TestCase):
    def test_every_row_has_one_letter_and_stands_once(self):
        seen, inside = set(), None
        for number, line in enumerate(ut.ROWS.read_text().splitlines(), 1):
            if line.startswith("//"):
                continue
            if line.startswith("#ifdef "):
                self.assertIsNone(inside, "line %d: an #ifdef inside another" % number)
                inside = line.split()[1]
                continue
            if line == "#endif":
                self.assertIsNotNone(inside, "line %d: #endif without #ifdef" % number)
                inside = None
                continue
            row = ut.ROW.match(line)
            self.assertIsNotNone(row, "line %d isn't a row: %s" % (number, line))
            self.assertIn(row.group(1), LETTERS, "line %d" % number)
            self.assertNotIn(row.group(2), seen, "line %d stands twice" % number)
            seen.add(row.group(2))
            if inside:
                # A bare name that one engine may not have is asked only where it is defined.
                self.assertEqual(row.group(2), inside, "line %d" % number)
        self.assertIsNone(inside)
        self.assertGreater(len(seen), 1500)

    def test_the_letters_in_the_header_are_the_ones_the_rows_may_use(self):
        header = ut.HEADER.read_text()
        for letter in LETTERS - set("?-"):
            self.assertIn("? '%s'" % letter, header, letter)

    def test_reading_a_build(self):
        rows = "// about\nROW(f, rs.FRandRange(f, f))\n#ifdef UE_PI\nROW(d, UE_PI)\n#endif\nROW(i, FMath::Wrap(i, i, i))\nROW(V, V + V)\n"
        log = "\n".join([
            "UnrealTypeRows.h:2:1: error: implicit instantiation of undefined template 'TUnrealTypeIs<100>'",
            "/somewhere/UnrealTypeRows.h:4:1: error: implicit instantiation of undefined template 'TUnrealTypeIs<102>'",
            "UnrealTypeRows.h:4:1: error: implicit instantiation of undefined template 'TUnrealTypeIs<102>'",
            "UnrealTypeRows.h:6:1: error: implicit instantiation of undefined template 'TUnrealTypeIs<45>'",
            "UnrealTypeRows.h:7:1: error: implicit instantiation of undefined template 'TUnrealTypeIs<'V'>'",
            "Other.cpp:7:1: error: something else",
        ])
        text, changed, silent, unclear = ut.rewrite(rows, ut.answers(log))
        self.assertEqual(text, "// about\nROW(d, rs.FRandRange(f, f))\n#ifdef UE_PI\nROW(f, UE_PI)\n#endif\nROW(-, FMath::Wrap(i, i, i))\nROW(V, V + V)\n")
        self.assertEqual(changed, [("f", "d", "rs.FRandRange(f, f)"), ("d", "f", "UE_PI"), ("i", "-", "FMath::Wrap(i, i, i)")])
        self.assertEqual((silent, unclear), ([], []))

    def test_a_build_that_stopped_early_or_disagrees_with_itself_is_not_trusted(self):
        rows = "ROW(f, FMath::Sin(f))\nROW(d, FMath::Sin(d))\n"
        log = "UnrealTypeRows.h:1:1: error: undefined template 'TUnrealTypeIs<102>'\nUnrealTypeRows.h:1:1: error: undefined template 'TUnrealTypeIs<100>'\n"
        text, changed, silent, unclear = ut.rewrite(rows, ut.answers(log))
        self.assertEqual((text, changed), (rows, []))
        self.assertEqual((silent, unclear), (["FMath::Sin(d)"], ["FMath::Sin(f)"]))

    def test_the_probe_keeps_the_rows_line_numbers(self):
        text = ut.probe_text("#pragma once\n#include \"CoreMinimal.h\"\n", "// one\nROW(f, FMath::Sin(f))\n")
        self.assertNotIn("#pragma once", text)
        lines = text.splitlines()
        at = lines.index('#line 1 "UnrealTypeRows.h"')
        self.assertEqual(lines[at + 2], "ROW(f, FMath::Sin(f))")
        self.assertLess(lines.index('#include "CoreMinimal.h"'), at)


if __name__ == "__main__":
    unittest.main()
