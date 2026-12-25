"""Run with python Game/Tools/test_bake_props.py. Only a single triangle is baked."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import bake_props as props


class BakeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src, self.out = self.root / 'src', self.root / 'baked'
        self.src.mkdir()
        self.out.mkdir()
        self.columns = {'columns': [[0, 1], [1, 1]], 'pieces': {'Triangle': 1}}
        (self.out / 'columns.json').write_text(json.dumps(self.columns))
        (self.out / 'old').write_text('original')
        maps = self.root / 'maps'
        maps.mkdir()
        self.enterContext(patch.object(props, 'MAPS', maps))
        self.enterContext(patch.object(props, 'PIECES', {'Triangle': {'Triangle': {}}}))
        attrs = dict(POSITION=[np.eye(3)], NORMAL=[np.eye(3)], TEXCOORD_0=[np.zeros((3, 2))])
        props.save(self.src / 'Triangle.glb', {'Paint': dict(at=attrs, tris=[np.array([[0, 1, 2]])])})

    def assert_original(self, folder):
        self.assertEqual((folder / 'old').read_text(), 'original')
        self.assertEqual(json.loads((folder / 'columns.json').read_text()), self.columns)
        self.assertFalse((folder / 'props.json').exists())

    def test_missing_maps(self):
        props.MAPS.rmdir()
        with self.assertRaisesRegex(SystemExit, 'maps'):
            props.main(self.src, self.out)
        self.assert_original(self.out)

    def test_reject_output_containing_source(self):
        with self.assertRaisesRegex(SystemExit, 'inputs'):
            props.main(self.src, self.root)
        self.assert_original(self.out)

    def test_late_failure(self):
        with patch.object(props.join_paints, 'folder', side_effect=SystemExit('join failed')):
            with self.assertRaisesRegex(SystemExit, 'join failed'):
                props.main(self.src, self.out)
        self.assert_original(self.out)
        self.assertFalse(list(self.root.glob('.bake-*')))

    def test_swap_failure(self):
        replace = os.replace

        def fail_publish(src, dest):
            if dest == self.out and not str(src).endswith('.old'):
                raise PermissionError('busy')
            replace(src, dest)

        with patch.object(os, 'replace', side_effect=fail_publish), self.assertRaisesRegex(PermissionError, 'busy'):
            props.main(self.src, self.out)
        self.assert_original(self.out)
        self.assertFalse(list(self.root.glob('.bake-*')))

    def test_rollback_failure_keeps_backup(self):
        replace = os.replace

        def fail_both(src, dest):
            if dest == self.out:
                raise PermissionError('busy')
            replace(src, dest)

        with patch.object(os, 'replace', side_effect=fail_both), self.assertRaises(PermissionError):
            props.main(self.src, self.out)
        backup, = self.root.glob('.bake-*.old')
        self.assert_original(backup)

    def test_replace_preserves_columns(self):
        props.main(self.src, self.out)
        self.assertFalse((self.out / 'old').exists())
        self.assertEqual(json.loads((self.out / 'columns.json').read_text()), self.columns)
        self.assertTrue((self.out / 'joined/Triangle.glb').is_file())
        self.assertFalse(list(self.root.glob('.bake-*')))

    def test_first_bake(self):
        dst = self.root / 'new' / 'baked'
        props.main(self.src, dst)
        self.assertTrue((dst / 'props.exr').is_file())
        self.assertTrue((dst / 'joined/Triangle.glb').is_file())


if __name__ == '__main__':
    unittest.main()
