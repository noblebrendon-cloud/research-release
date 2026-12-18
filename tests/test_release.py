"""Black-box tests of the actual release_zip.py CLI. Uses disposable files only."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

TOOL = Path(__file__).resolve().parents[1] / 'research-release/scripts/release_zip.py'


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.stage = self.base / 'stage'
        self.stage.mkdir()
        self.file = self.stage / 'notes.md'
        self.file.write_bytes(b'alpha')
        self.spec = self.base / 'inventory.json'
        self.output = self.base / 'Sample-v1.zip'

    def cli(self, *args, rc=0):
        r = subprocess.run([sys.executable, '-I', '-B', TOOL, *args],
                           capture_output=True, cwd=self.base, timeout=15)
        self.assertEqual(r.returncode, rc, r.stderr or r.stdout)
        obj = json.loads(r.stderr if rc == 2 else r.stdout)
        if rc == 2:
            self.assertTrue(obj['error'])
        return obj

    def review(self):
        data = self.cli('inventory', self.stage)
        self.spec.write_text(json.dumps(data), encoding='utf-8')
        return data

    def pack(self, out=None, day='2026-12-17', rc=0):
        return self.cli('pack', self.stage, out or self.output,
                        '--inventory', self.spec, '--date', day, rc=rc)

    def blocked(self, name):
        (self.stage / name).write_bytes(b'test')
        self.cli('inventory', self.stage, rc=2)

    def bad_root(self, name):
        self.review()
        target = self.base / name
        self.pack(target, rc=2)
        self.assertFalse(target.exists())

    def drift(self):
        self.assertIn('differs', self.pack(rc=2)['error'])
        self.assertFalse(self.output.exists())

    def test_01_inventory(self):
        self.assertEqual(self.review(), {'format': 'release-files-v1', 'files': [
            {'path': 'notes.md', 'bytes': 5, 'sha256': hashlib.sha256(b'alpha').hexdigest()}]})

    def test_02_empty_stage(self):
        self.file.unlink()
        self.cli('inventory', self.stage, rc=2)

    def test_03_embedded_output(self):
        self.review()
        self.pack(self.stage / 'inside.zip', rc=2)
        self.assertFalse((self.stage / 'inside.zip').exists())

    def test_04_date_outside_zip_range(self):
        self.review()
        self.pack(day='1979-12-31', rc=2)

    def test_05_parent_root(self):
        self.bad_root('...zip')

    def test_06_current_root(self):
        self.bad_root('..zip')

    def test_07_trailing_space(self):
        self.bad_root('name .zip')

    def test_08_trailing_dot(self):
        self.bad_root('name..zip')

    def test_09_environment_root(self):
        self.bad_root('.env.zip')

    def test_10_same_length_edit(self):
        self.review()
        self.file.write_bytes(b'bravo')
        self.drift()

    def test_11_insert(self):
        self.review()
        (self.stage / 'new').touch()
        self.drift()

    def test_12_rename(self):
        self.review()
        self.file.rename(self.stage / 'other')
        self.drift()

    def test_13_environment_file(self):
        self.blocked('.env')

    def test_14_case_collision(self):
        if (self.stage / 'NOTES.md').exists():
            self.skipTest('Case-insensitive filesystem')
        self.blocked('NOTES.md')

    @unittest.skipIf(os.name == 'nt', 'Backslash is a Windows path separator')
    def test_15_backslash(self):
        self.blocked(r'a\b')

    def test_16_private_key_extension(self):
        self.blocked('private.key')

    @unittest.skipIf(os.name == 'nt', 'Reserved Windows filename')
    def test_17_device_name(self):
        self.blocked('CON.txt')

    def test_18_symlink(self):
        try:
            (self.stage / 'link').symlink_to(self.file)
        except OSError as exc:
            self.skipTest(str(exc))
        self.cli('inventory', self.stage, rc=2)

    def test_19_hard_link(self):
        os.link(self.file, self.base / 'alias')
        self.cli('inventory', self.stage, rc=2)

    def test_20_vcs_directory(self):
        (self.stage / '.git').mkdir()
        self.cli('inventory', self.stage, rc=2)

    def test_21_archive_structure_and_replay(self):
        (self.stage / 'data').mkdir()
        (self.stage / 'data/rows').write_bytes(b'row')
        self.review()
        result = self.pack()
        self.assertEqual(result['sha256'], hashlib.sha256(self.output.read_bytes()).hexdigest())
        self.assertEqual(result['bytes'], self.output.stat().st_size)
        self.assertEqual(result['files'], 2)
        with zipfile.ZipFile(self.output) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.namelist(), ['Sample-v1/data/rows', 'Sample-v1/notes.md'])
            self.assertEqual(z.read(z.namelist()[1]), b'alpha')
            for entry in z.infolist():
                self.assertEqual(entry.date_time, (2026, 12, 17, 0, 0, 0))
                self.assertEqual(entry.external_attr >> 16, 0o100644)
        copy = self.base / 'replay' / self.output.name
        copy.parent.mkdir()
        os.utime(self.file, (1, 1))
        self.pack(copy)
        self.assertEqual(self.output.read_bytes(), copy.read_bytes())

    def test_22_refuse_overwrite(self):
        self.review()
        self.output.write_bytes(b'preserve')
        self.pack(rc=2)
        self.assertEqual(self.output.read_bytes(), b'preserve')

    def test_23_equal_copies(self):
        copy = shutil.copyfile(self.file, self.base / 'copy')
        report = self.cli('compare', hashlib.sha256(b'alpha').hexdigest(), self.file, copy)
        self.assertTrue(report['all_match'])
        self.assertEqual([x['name'] for x in report['copies_in_argument_order']], ['notes.md', 'copy'])

    def test_24_one_byte_changed(self):
        copy = self.base / 'copy'
        copy.write_bytes(b'alphb')
        report = self.cli('compare', hashlib.sha256(b'alpha').hexdigest(), self.file, copy, rc=1)
        self.assertFalse(report['all_match'])
        self.assertEqual([x['match'] for x in report['copies_in_argument_order']], [True, False])

    def test_25_missing_copy(self):
        self.cli('compare', '0' * 64, self.base / 'missing', rc=2)

    def test_26_bad_digest(self):
        self.cli('compare', 'x' * 64, self.file, rc=2)

    def test_27_duplicate_input(self):
        self.assertIn('twice', self.cli('compare', '0' * 64, self.file, self.file, rc=2)['error'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
