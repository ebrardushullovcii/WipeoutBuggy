"""Tests phone_licenses.py with a pretend engine: python test_phone_licenses.py. Needs only Python."""
import contextlib, io, tempfile, unittest, zipfile
from pathlib import Path

import make_zip, phone_licenses


class PhoneLicenses(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.at = Path(tmp.name); self.out = self.at / "Data/Licenses"
        for i in range(120): self.put(f"Source/ThirdParty/Licenses/Part{i}_License.txt", f"License {i % 60}\r\nfrée\tto use\f".encode("utf-16" if i % 2 else "utf-8"))
        self.put("Source/ThirdParty/Licenses/More/One_License.pdf", b"%PDF")
        self.put("Source/ThirdParty/Licenses/More/Old.doc", b"Plain words")
        with zipfile.ZipFile(self.at / "Engine/Source/ThirdParty/Licenses/New.docx", "w") as z: z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:t>In</w:t><w:t> Word</w:t></w:p></w:document>')
        for name in make_zip.ACL_FILES: self.put(f"{make_zip.ACL}/{name}", b"MIT License")
        for name, where in make_zip.IN_SOURCE.items(): self.put(f"Source/ThirdParty/{where.replace('**', 'a').replace('*', 'b')}", f"/*\n * Copyright {name}\n *\n * Be kind.\n */\n#pragma once".encode())

    def put(self, name, data):
        f = self.at / "Engine" / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)

    def write(self):
        with contextlib.redirect_stdout(io.StringIO()): phone_licenses.write(self.at / "Engine", self.out)
        body = (self.out / "texts.txt").read_bytes()
        rows = [r.split("\t") for r in (self.out / "list.tsv").read_text(encoding="utf-8").splitlines()]
        return [(int(w), name, body[int(at):int(at) + int(size)].decode("utf-8")) for w, name, about, at, size in rows], body

    def test_every_text_is_there(self):
        rows, body = self.write()
        self.assertEqual([r[1] for r in rows[:4]], ["Bowlby One", "Barlow", "Animation Compression Library", "About these licenses"])
        self.assertTrue(all("SIL OPEN FONT LICENSE" in r[2].upper() for r in rows[:2]))
        self.assertNotIn("One", [r[1] for r in rows])  # a PDF
        parts = {name: text for where, name, text in rows[4:]}
        self.assertEqual(len(parts), 127)
        self.assertEqual(parts["OpenJPH"], "Copyright OpenJPH\n\nBe kind.\n")
        for i in range(120): self.assertEqual(parts[f"Part{i}"], f"License {i % 60}\nfrée    to use\n")
        self.assertEqual((parts["Old"], parts["New"]), ("Plain words\n", "In Word\n"))
        self.assertEqual(body.count(b"License 7\n"), 1)  # the same text is only there once

    def test_missing(self):
        (self.at / "Engine" / make_zip.ACL / "LICENSE").unlink()
        with self.assertRaisesRegex(make_zip.Wrong, "LICENSE is missing"): self.write()

    def test_package(self):
        self.write(); ipa = self.at / "game.ipa"
        quiet = lambda: contextlib.redirect_stdout(io.StringIO())
        with zipfile.ZipFile(ipa, "w") as z: z.writestr("Payload/a.app/other.txt", "x")
        with self.assertRaisesRegex(make_zip.Wrong, "aren't in"): phone_licenses.check(ipa, self.out)
        with zipfile.ZipFile(ipa, "w") as z:
            for name in phone_licenses.FILES: z.write(self.out / name, "Payload/a.app/cookeddata/wipeoutbuggy/content/data/licenses/" + name)
        with quiet(): phone_licenses.check(ipa, self.out); phone_licenses.check(self.at, self.out)


if __name__ == "__main__": unittest.main()
