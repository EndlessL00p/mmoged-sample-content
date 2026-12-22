"""Checks this repository's assets and makes a pack of them (README.md, "A pack").

    python3 Pack.py --check              # check only
    python3 Pack.py <version> [<folder>] # check, then write <folder>/MMOGEDSampleContent-<version>.zip and its .sha256

The check: every file under the asset folders has an entry in Assets.yaml, its own or its folder's, and every entry
is CC0. A glTF's buffers and images are covered by the glTF's entry, as they are the one asset. No file may be a Git LFS
pointer, which a clone without `git lfs pull` leaves in place of the file.

The pack is every file Git tracks but Source/ and this repository's own documents, at its path, with Assets.yaml. It is
the same bytes from the same files on every machine: its entries are sorted, dated 1980, and stored or deflated by
kind. Needs Python 3 and Git, nothing else.
"""
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
ASSET_FOLDERS = ('Kits/', 'Materials/', 'Nature/', 'Props/')
# What the repository holds for itself, not for a pack.
LEFT_OUT = ('Source/',)
OWN_FILES = {'.gitattributes', '.gitignore', 'AGENTS.md', 'CLAUDE.md', 'AssetsHandover.md', 'Pack.py', 'Sources.md'}
LICENCE = 'CC0-1.0'
LFS_POINTER = b'version https://git-lfs.github.com/spec/'
# Already compressed: stored, so the pack is not slower to make or read for nothing.
STORED = {'.png', '.jpg', '.jpeg', '.zip', '.ogg', '.flac'}


def read_entries(text):
    """Assets.yaml's entries, as {Path: {Field: value}}: the file's own simple layout, read without a YAML library."""
    entries = {}
    current = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        started = re.match(r'^  - Path: (.+?)\s*$', line)
        if started:
            path = started.group(1)
            if path in entries:
                raise ValueError(f'Assets.yaml, line {number}: {path} has a second entry')
            current = entries.setdefault(path, {})
            continue
        field = re.match(r'^    ([A-Za-z]+): ?(.*?)\s*$', line)
        if field and current is not None:
            current[field.group(1)] = field.group(2)
    return entries


def tracked_files():
    """What Git tracks, but the empty files that keep a folder there."""
    listed = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, check=True, capture_output=True).stdout
    return sorted(name for name in listed.decode('utf-8').split('\0') if name and PurePosixPath(name).name != '.gitkeep')


def gltf_parts(path):
    """The files a glTF names, its buffers and images, beside it."""
    try:
        document = json.loads((ROOT / path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    folder = PurePosixPath(path).parent
    named = [each.get('uri') for each in document.get('buffers', []) + document.get('images', [])]
    return [str(folder / uri) for uri in named if uri and not uri.startswith('data:')]


def check(files):
    problems = []
    entries = read_entries((ROOT / 'Assets.yaml').read_text(encoding='utf-8'))
    for path, fields in entries.items():
        if fields.get('Licence') != LICENCE:
            problems.append(f'{path}: its licence is {fields.get("Licence") or "not given"}, and only {LICENCE} may be here')
    covered = set()
    for path in files:
        if path.endswith('.gltf') and covers(entries, path):
            covered.update(gltf_parts(path))
    for path in files:
        if not path.startswith(ASSET_FOLDERS):
            continue
        if not covers(entries, path) and path not in covered:
            problems.append(f'{path} has no entry in Assets.yaml, of its own or its folder\'s')
        with open(ROOT / path, 'rb') as read:
            if read.read(len(LFS_POINTER)) == LFS_POINTER:
                problems.append(f'{path} is a Git LFS pointer: run git lfs pull')
    return problems


def covers(entries, path):
    return any(path == each or path.startswith(each.rstrip('/') + '/') for each in entries)


def packed(files):
    return [path for path in files if not path.startswith(LEFT_OUT) and path not in OWN_FILES]


def write_pack(files, version, folder):
    folder.mkdir(parents=True, exist_ok=True)
    pack = folder / f'MMOGEDSampleContent-{version}.zip'
    written = pack.with_suffix('.zip.part')
    with zipfile.ZipFile(written, 'w') as archive:
        for path in files:
            info = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_STORED if Path(path).suffix.lower() in STORED else zipfile.ZIP_DEFLATED
            archive.writestr(info, (ROOT / path).read_bytes(), compresslevel=9)
    written.replace(pack)
    digest = hashlib.sha256(pack.read_bytes()).hexdigest()
    pack.with_suffix('.zip.sha256').write_text(f'{digest}  {pack.name}\n', encoding='utf-8')
    return pack, digest


def main(arguments):
    if not arguments or arguments[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if arguments else 2
    files = tracked_files()
    problems = check(files)
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(f'{len(problems)} problem(s): no pack made', file=sys.stderr)
        return 1
    contents = packed(files)
    print(f'Checked: {len(contents)} files to pack, every asset entered and {LICENCE}')
    if arguments[0] == '--check':
        return 0
    version = arguments[0]
    if not re.fullmatch(r'[0-9A-Za-z.-]+', version):
        print(f'{version} is not a version: letters, digits, dots and dashes', file=sys.stderr)
        return 2
    folder = Path(arguments[1]) if len(arguments) > 1 else ROOT / 'Packs'
    pack, digest = write_pack(contents, version, folder)
    print(f'Wrote {pack}, {pack.stat().st_size} bytes\nSHA-256 {digest}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
