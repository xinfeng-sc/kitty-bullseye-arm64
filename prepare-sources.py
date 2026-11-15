"""Create a reproducible Slang source archive from pinned Git objects.

Upstream bypy generates a timestamp-dependent tarball from a recursive clone
and compares it with a locally generated hash. Pin Git objects instead, then
record the normalized archive's hash in this build's source manifest.
"""
import hashlib
import json
import pathlib
import subprocess
import tempfile

manifest = pathlib.Path('/src/bypy/sources.json')
data = json.loads(manifest.read_text())
zlib = next(dep for dep in data if dep['name'].startswith('zlib '))
zlib['unix']['urls'] = ['https://github.com/madler/zlib/releases/download/v{version}/{filename}']
slang = next(dep for dep in data if dep['name'].startswith('slang '))
assert slang['name'] == 'slang 2026.14.1'
commit = '7c58a326b1f3812411a204b19cb01e323d8f6010'
archive = pathlib.Path('/sources/slang-2026.14.1.tar.gz')
receipt = pathlib.Path('/sources/slang-2026.14.1.git.json')
if not (archive.exists() and receipt.exists()):
    with tempfile.TemporaryDirectory(prefix='slang-source-') as folder:
        src = pathlib.Path(folder) / 'slang-2026.14.1'
        subprocess.run(['git', 'clone', '--depth', '1', '--branch', 'v2026.14.1',
                        '--recurse-submodules', '--shallow-submodules',
                        'https://github.com/shader-slang/slang.git', str(src)], check=True)
        actual = subprocess.check_output(['git', '-C', str(src), 'rev-parse', 'HEAD'], text=True).strip()
        assert actual == commit, (actual, commit)
        submodules = subprocess.check_output(['git', '-C', str(src), 'submodule', 'status', '--recursive'], text=True)
        assert all(line.startswith(' ') for line in submodules.splitlines()), submodules
        subprocess.run(['tar', '--sort=name', '--mtime=@0', '--owner=0', '--group=0',
                        '--numeric-owner', '--exclude=.git', '-czf', str(archive),
                        '-C', folder, src.name], check=True)
        digest = hashlib.file_digest(archive.open('rb'), 'sha256').hexdigest()
        receipt.write_text(json.dumps({'commit': commit, 'submodules': submodules, 'sha256': digest}, indent=2))
info = json.loads(receipt.read_text())
assert info['commit'] == commit
assert hashlib.file_digest(archive.open('rb'), 'sha256').hexdigest() == info['sha256']
slang['unix']['hash'] = 'sha256:' + info['sha256']
manifest.write_text(json.dumps(data, indent=2) + '\n')
out = pathlib.Path('/pipeline/output')
out.mkdir(exist_ok=True)
(out / 'DEPENDENCY-SOURCES.json').write_text(manifest.read_text())
(out / 'SLANG-SOURCE.json').write_text(receipt.read_text())
print('Verified pinned Slang source:', info)
