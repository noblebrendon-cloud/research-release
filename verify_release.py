"""Check the reviewed source list and rebuild this version twice, offline."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SUMS = 'SHA256SUMS.txt'
TOOL = 'research-release/scripts/release_zip.py'
NAME = 'Research-Release-v1.0.zip'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_verified(stage):
    entries = (ROOT / SUMS).read_text(encoding='utf-8').splitlines()
    seen = set()
    for line in entries:
        digest, name = line.split('  ', 1)
        file = ROOT / name
        if (name in seen or name == SUMS or not name or Path(name).is_absolute()
                or '..' in Path(name).parts or file.is_symlink()
                or not file.resolve().is_relative_to(ROOT) or sha(file) != digest):
            raise SystemExit(f'Invalid manifest entry or content mismatch for {name!r}')
        seen.add(name)
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, target)
    if len(seen) != 15:
        raise SystemExit('Unexpected number of files in the v1.0 manifest')
    shutil.copyfile(ROOT / SUMS, stage / SUMS)
    print(f'Checked {len(seen)} files against {SUMS}', flush=True)


def build(stage, out):
    out.mkdir()
    command = [sys.executable, '-I', '-B', stage / TOOL]
    spec = out / 'inventory.json'
    spec.write_bytes(subprocess.check_output([*command, 'inventory', stage]))
    archive = out / NAME
    data = subprocess.check_output([*command, 'pack', stage, archive,
                                    '--date', '2026-12-17', '--inventory', spec])
    if json.loads(data)['sha256'] != sha(archive):
        raise SystemExit('Pack result differs from file on disk')
    return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='Also compare to an existing ZIP')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        stage = base / 'stage'
        stage.mkdir()
        copy_verified(stage)
        subprocess.run([sys.executable, '-I', '-B', stage / 'tests/test_release.py'],
                       cwd=stage, check=True)
        a = build(stage, base / 'first')
        b = build(stage, base / 'second')
        if a.read_bytes() != b.read_bytes():
            raise SystemExit('Rebuilds differ')
        print(f'Rebuilds identical | {a.stat().st_size} bytes | SHA-256 {sha(a)}')
        if args.archive is not None:
            if a.read_bytes() != args.archive.read_bytes():
                raise SystemExit('Archive differs. Check its published SHA-256 and the build runtime.')
            print('Rebuild matches the supplied archive byte for byte.')


if __name__ == '__main__':
    main()
