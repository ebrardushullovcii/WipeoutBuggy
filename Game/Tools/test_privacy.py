"""Exercise the actual Git hooks against disposable local repositories."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = '/'.join(['', 'Users', 'example', 'file'])
ADDRESS = 'example' + '@' + 'gmail' + '.invalid'


class Hooks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / 'work'
        self.repo.mkdir()
        # Simulate Python without the optional module, even on an art workstation.
        (self.root / 'zstandard.py').write_text('raise ImportError\n')
        self.env = dict(os.environ, BLENDER_PYTHON=Path(sys.executable).as_posix(),
                        PYTHONPATH=str(self.root), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
        for key in list(self.env):
            if key.startswith(('GIT_AUTHOR_', 'GIT_COMMITTER_')) or key in (
                    'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR'):
                del self.env[key]
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test' + '@' + 'example.invalid')
        shutil.copytree(ROOT / '.githooks', self.repo / '.githooks')
        (self.repo / 'art').mkdir()
        shutil.copyfile(ROOT / 'art/privacy.py', self.repo / 'art/privacy.py')
        self.git('add', '.')
        # Existing remote history must stay outside the push check.
        self.git('commit', '-qm', 'already published ' + PRIVATE)
        self.git('init', '-q', '--bare', '-b', 'main', '../remote')
        self.git('remote', 'add', 'origin', '../remote')
        self.git('push', '-q', 'origin', 'main')

    def git(self, *args, reject=False, **env):
        p = subprocess.run(['git', *args], cwd=self.repo, env=dict(self.env, **env),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertEqual(p.returncode != 0, reject, p.stdout)
        return p.stdout

    def enable(self):
        self.git('config', 'core.hooksPath', '.githooks')

    def stage(self, name, data):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.git('add', '--', name)

    def test_hook_wiring(self):
        entries = subprocess.check_output(['git', 'ls-files', '-s', '.githooks'], cwd=ROOT).decode()
        for name in ('pre-commit', 'pre-push', 'python.sh'):
            self.assertRegex(entries, r'100755 \w+ 0\t.githooks/' + name)
            self.assertNotIn(b'\r', (ROOT / '.githooks' / name).read_bytes())

    def test_sparse_checkout_and_staged_content(self):
        self.enable()
        self.git('update-index', '--skip-worktree', 'art/privacy.py')
        shutil.rmtree(self.repo / 'art')
        self.stage('with space', PRIVATE.encode())
        (self.repo / 'with space').write_text('fixed only on disk')
        out = self.git('commit', '-qm', 'bad', reject=True)
        self.assertIn('with space', out)
        self.assertNotIn(PRIVATE, out)
        self.git('add', 'with space')
        self.git('commit', '-qm', 'clean')
        self.git('push', 'origin', 'HEAD:refs/heads/clean')

    def test_path_python_without_blender(self):
        self.enable()
        self.stage('plain', b'checked with Python on PATH')
        self.git('commit', '-qm', 'plain', BLENDER_PYTHON='', PROGRAMFILES=str(self.root),
                 PATH=str(Path(sys.executable).parent) + os.pathsep + self.env['PATH'])

    def test_multi_ref_push_blocks_unreadable_model(self):
        self.stage('packed.blend', b'\x28\xb5\x2f\xfd' + bytes(24))
        self.git('commit', '-qm', 'packed')
        self.enable()
        out = self.git('push', 'origin', 'HEAD~1:refs/heads/clean', 'HEAD:refs/heads/model', reject=True)
        self.assertIn('packed.blend', out)
        self.assertIn('zstandard', out)
        self.assertEqual(self.git('ls-remote', 'origin', 'refs/heads/clean'), '')

    def test_missing_rules_block_commit(self):
        self.enable()
        self.git('rm', 'art/privacy.py')
        self.assertIn('art/privacy.py', self.git('commit', '-qm', 'missing', reject=True))

    def test_untracked_rules_cannot_cover_a_deletion(self):
        self.git('rm', '--cached', 'art/privacy.py')
        self.assertTrue((self.repo / 'art/privacy.py').is_file())
        self.assertIn('art/privacy.py', self.git('-c', 'core.hooksPath=.githooks',
                                                'commit', '-qm', 'missing', reject=True))
        self.git('commit', '-qm', 'missing')
        self.enable()
        self.assertIn('art/privacy.py', self.git('push', 'origin', 'main', reject=True))
        self.git('add', 'art/privacy.py')
        self.git('commit', '-qm', 'restore')
        self.assertIn('art/privacy.py', self.git('push', 'origin', 'main', reject=True))

    def test_private_filename_is_redacted_by_both_hooks(self):
        self.stage('public/' + ADDRESS + '.txt', b'clean')
        commit = self.git('-c', 'core.hooksPath=.githooks', 'commit', '-qm', 'name', reject=True)
        self.git('commit', '-qm', 'name')
        self.enable()
        push = self.git('push', 'origin', 'main', reject=True)
        for out in (commit, push):
            self.assertIn('private path', out)
            self.assertNotIn(ADDRESS, out)

    def test_truncated_model_block(self):
        self.enable()
        block = b'DATA' + (2048).to_bytes(4, 'little') + bytes(16)
        self.stage('short.blend', b'BLENDER-v300' + block + bytes(1100))
        out = self.git('commit', '-qm', 'short', reject=True)
        self.assertIn('damaged .blend', out)

    def test_plain_model_and_unreadable_models(self):
        self.enable()
        self.stage('good.blend', b'BLENDER-v300ENDB' + bytes(20))
        self.git('commit', '-qm', 'uncompressed')
        self.stage('compressed.blend', b'\x28\xb5\x2f\xfd' + bytes(24))
        self.stage('bad.blend', b'BLENDER-v300')
        self.stage('unknown.blend', b'unknown')
        out = self.git('commit', '-qm', 'unreadable', reject=True)
        for label in ('compressed.blend', 'bad.blend', 'unknown.blend', 'zstandard'):
            self.assertIn(label, out)
        self.assertNotIn('Traceback', out)

    def test_notes_and_fonts(self):
        self.enable()
        self.stage('notes/plan', b'plan')
        self.stage('font', b'OTTO')
        out = self.git('commit', '-qm', 'bad', reject=True)
        self.assertIn('working note', out)
        self.assertIn('font file', out)

    def test_new_branch_checks_intermediate_versions_even_on_another_remote(self):
        self.stage('nested/privacy.py', PRIVATE.encode())
        self.git('commit', '-qm', 'first')
        self.stage('nested/privacy.py', b'fixed later')
        self.git('commit', '-qm', 'second')
        self.git('update-ref', 'refs/remotes/other/main', 'HEAD')
        self.enable()
        out = self.git('push', 'origin', 'HEAD:refs/heads/topic', reject=True)
        self.assertIn('nested/privacy.py', out)
        self.assertNotIn(PRIVATE, out)

    def test_stale_tracking_ref_does_not_hide_unpublished_commits(self):
        self.stage('unpublished', PRIVATE.encode())
        self.git('commit', '-qm', 'first')
        # Both the tracking ref and the fetch URL know the commit, the push URL doesn't.
        self.git('init', '-q', '--bare', '../other')
        self.git('push', '../other', 'main')
        self.git('remote', 'set-url', 'origin', '../other')
        self.git('remote', 'set-url', '--push', 'origin', '../remote')
        self.git('update-ref', 'refs/remotes/origin/old', 'HEAD')
        self.git('rm', 'unpublished')
        self.git('commit', '-qm', 'removed')
        self.enable()
        out = self.git('push', 'origin', 'HEAD:refs/heads/topic', reject=True)
        self.assertIn('unpublished', out)
        self.assertNotIn(PRIVATE, out)

    def test_back_merge_skips_published_compressed_model(self):
        self.git('branch', 'topic')
        # A single raw block in a Zstandard frame.
        self.stage('packed.blend', b'\x28\xb5\x2f\xfd\x20\x24\x21\x01\x00BLENDER-v300ENDB' + bytes(20))
        self.git('commit', '-qm', 'model')
        self.git('push', 'origin', 'main')
        self.git('checkout', '-q', 'topic')
        self.git('commit', '--allow-empty', '-qm', 'local')
        self.git('merge', '-qm', 'back merge', 'origin/main')
        self.enable()
        out = self.git('push', 'origin', 'topic')
        self.assertIn('Commits checked: 2, file versions: 0, problems: 0', out)

    def test_merge_checks_resolutions_and_new_paths(self):
        self.git('branch', 'topic')
        self.stage('conflict', b'upstream')
        self.git('commit', '-qm', 'upstream')
        self.git('push', 'origin', 'main')
        self.git('checkout', '-q', 'topic')
        self.stage('conflict', b'local')
        self.git('commit', '-qm', 'local')
        self.assertIn('CONFLICT', self.git('merge', 'origin/main', reject=True))
        self.stage('conflict', PRIVATE.encode())
        self.stage('notes/plan', b'plan')
        self.git('commit', '-qm', 'resolve')
        self.enable()
        out = self.git('push', 'origin', 'topic', reject=True)
        self.assertIn('private data: conflict', out)
        self.assertIn('working note: notes/plan', out)
        self.assertNotIn(PRIVATE, out)

    def test_force_push_checks_replacement_and_deletion_skips_it(self):
        self.git('push', 'origin', 'HEAD:refs/heads/topic')
        self.git('commit', '--allow-empty', '-qm', 'old')
        self.git('push', 'origin', 'HEAD:refs/heads/topic')
        self.git('commit', '--amend', '--allow-empty', '-qm', PRIVATE)
        self.enable()
        out = self.git('push', '--force', 'origin', 'HEAD:refs/heads/topic', reject=True)
        self.assertIn('message', out)
        self.assertIn('Commits checked: 1, file versions: 0, problems: 1', out)
        self.assertNotIn(PRIVATE, out)
        self.git('push', 'origin', '--delete', 'topic')

    def test_author_and_committer(self):
        self.git('commit', '--allow-empty', '-qm', 'first', GIT_AUTHOR_EMAIL=ADDRESS)
        self.git('commit', '--allow-empty', '-qm', 'second', GIT_COMMITTER_EMAIL=ADDRESS)
        self.enable()
        out = self.git('push', 'origin', 'main', reject=True)
        self.assertIn('problems: 2', out)
        self.assertNotIn(ADDRESS, out)

    def test_same_blob_different_path(self):
        self.stage('notes/copy', (self.repo / 'art/privacy.py').read_bytes())
        self.git('commit', '-qm', 'copy')
        self.enable()
        self.assertIn('notes/copy', self.git('push', 'origin', 'main', reject=True))


if __name__ == '__main__': unittest.main()
