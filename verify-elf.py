"""Reject ELF architectures or glibc imports incompatible with Bullseye ARM64."""
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(sys.argv[1])
count = 0
errors = []
for path in sorted(root.rglob('*')):
    if not path.is_file() or path.is_symlink():
        continue
    with path.open('rb') as stream:
        if stream.read(4) != b'\x7fELF':
            continue
    count += 1
    header = subprocess.check_output(['readelf', '-h', str(path)], text=True)
    if not re.search(r'Machine:\s+AArch64', header):
        errors.append(f'Wrong architecture: {path}')
    symbols = subprocess.check_output(['readelf', '-W', '--dyn-syms', str(path)], text=True)
    imports = '\n'.join(line for line in symbols.splitlines() if ' UND ' in line)
    versions = sorted(set(re.findall(r'@GLIBC_([0-9.]+)', imports)), key=lambda v: tuple(map(int, v.split('.'))))
    print(f'{path.relative_to(root)}: GLIBC_{versions[-1] if versions else "none"}')
    for version in versions:
        if tuple(map(int, version.split('.'))) > (2, 31):
            errors.append(f'{path.relative_to(root)} requires GLIBC_{version}')
    # Resolve relocations as well as DT_NEEDED, using only the clean test OS
    # and packaged libraries. This also checks GLIBCXX/CXXABI dependencies.
    import os
    env = dict(os.environ, LD_LIBRARY_PATH=str(root / 'lib'))
    result = subprocess.run(['ldd', '-r', str(path)], env=env, capture_output=True, text=True)
    output = result.stdout + result.stderr
    if 'not found' in output:
        errors.append(f'{path.relative_to(root)}: {output}')
assert count > 50, f'Incomplete package: only {count} ELF files'
print(f'Checked {count} ELF files')
if errors:
    raise SystemExit('\n'.join(errors))
print('PASS: AArch64, GLIBC <= 2.31, all shared-library versions resolved')
