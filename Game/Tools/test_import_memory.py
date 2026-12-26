"""python -m unittest Game/Tools/test_import_memory.py: the import notices a file in Content that isn't the one it saved, and nothing else."""
import json, os, shutil, sys, tempfile, time, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import import_memory as im


class Files(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.dir)
        self.content = os.path.join(self.dir, 'Content'); self.memo = os.path.join(self.dir, 'round.json')
        self.keys = ['/Game/Art/Props/props', '/Game/Art/Props/Whale', '/Game/Art/Crowd/Kip_0']
        for i, k in enumerate(self.keys): self.put(k, b'file %d ' % i * 1000)
        self.write({k: 'what the art looked like' for k in self.keys})

    def put(self, key, data, when=None):
        path = im.file_of(self.content, key); os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f: f.write(data)
        if when: os.utime(path, ns=(when, when))
        return path

    def write(self, known):
        with open(self.memo, 'w') as f: json.dump(known, f)

    def notes(self): return {k: v for k, v in im.read(self.memo).items() if k.startswith(im.MARK)}

    def test_a_file_is_the_same_until_its_bytes_change(self):
        path = im.file_of(self.content, self.keys[0]); old = im.look(path)
        self.assertEqual(im.same(old, path), (True, None))
        os.utime(path, ns=(1_700_000_000_000_000_000,) * 2)  # copied to another disk: a new time and the same bytes
        still, new = im.same(old, path)
        self.assertTrue(still); self.assertEqual(new, im.look(path)); self.assertNotEqual(new, old)
        self.put(self.keys[0], b'file 9 ' * 1000)  # the same size, other bytes
        self.assertEqual(im.same(old, path), (False, None))
        self.put(self.keys[0], b'shorter')
        self.assertEqual(im.same(old, path), (False, None))

    def test_a_file_with_the_same_size_and_time_is_not_read(self):
        path = im.file_of(self.content, self.keys[0]); old = im.look(path)
        was = im.look; im.look = lambda p: self.fail('read ' + p); self.addCleanup(setattr, im, 'look', was)
        self.assertEqual(im.same(old, path), (True, None))

    def test_only_what_this_run_wrote_is_written_down(self):
        long_ago = time.time_ns() - 10 ** 12
        for k in self.keys[1:]: os.utime(im.file_of(self.content, k), ns=(long_ago, long_ago))
        new = im.settle(self.memo, self.content, since=time.time_ns() - 10 ** 10)
        self.assertEqual(sorted(new), [im.MARK + self.keys[0]])
        self.assertEqual(im.read(self.memo)[self.keys[0]], 'what the art looked like')  # the rest of the list stays
        self.assertEqual(im.settle(self.memo, self.content, since=time.time_ns() - 10 ** 10), {})  # nothing new the second time

    def test_what_the_caller_saw_is_written_down_too(self):
        long_ago = time.time_ns() - 10 ** 12
        for k in self.keys: os.utime(im.file_of(self.content, k), ns=(long_ago, long_ago))
        seen = {im.MARK + self.keys[2]: im.look(im.file_of(self.content, self.keys[2]))}
        im.settle(self.memo, self.content, seen)
        self.assertEqual(self.notes(), seen)

    def test_adopt_and_check(self):
        self.assertEqual(im.differing(self.memo, self.content), [])  # a memory from before knows no file, so none differs
        self.assertEqual(len(im.settle(self.memo, self.content, since=None)), 3)
        self.assertEqual(im.differing(self.memo, self.content), [])
        self.put(self.keys[0], b'an older file, put back by hand', when=1_700_000_000_000_000_000)
        os.remove(im.file_of(self.content, self.keys[1]))
        self.assertEqual(im.differing(self.memo, self.content), [(self.keys[1], 'is gone'), (self.keys[0], 'is another file')])
        self.assertEqual(sorted(im.settle(self.memo, self.content, since=None, only={self.keys[0]})), [im.MARK + self.keys[0]])
        self.assertEqual(im.differing(self.memo, self.content), [(self.keys[1], 'is gone')])

    def test_names_that_are_no_files_are_left_out(self):
        known = im.read(self.memo); known['paint of something'] = 'x'; known['/Game/Art/Gone'] = 'y'; self.write(known)
        self.assertEqual(len(im.settle(self.memo, self.content, since=None)), 3)

    def test_no_memory_is_no_error(self):
        os.remove(self.memo)
        self.assertEqual(im.settle(self.memo, self.content, since=None), {})
        self.assertFalse(os.path.exists(self.memo))


if __name__ == '__main__':
    unittest.main()
