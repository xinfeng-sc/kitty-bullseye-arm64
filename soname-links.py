def ensure_soname_links(env):
    """Keep each copied library reachable by its ELF loader identity."""
    import os
    import subprocess

    for entry in list(os.scandir(env.lib_dir)):
        if not entry.is_file() or entry.is_symlink():
            continue
        with open(entry.path, 'rb') as stream:
            if stream.read(4) != b'\x7fELF':
                continue
        dynamic = subprocess.check_output(['readelf', '-d', entry.path], text=True)
        aliases = set()
        # Some SQLite builds omit DT_SONAME entirely. Consumers then record
        # libsqlite3.so, so retain the unversioned linker-name alias as well.
        if '.so.' in entry.name:
            aliases.add(entry.name.split('.so.', 1)[0] + '.so')
        for line in dynamic.splitlines():
            if '(SONAME)' in line:
                aliases.add(line.split('[', 1)[1].split(']', 1)[0])
                break
        for soname in sorted(aliases):
            if soname != os.path.basename(soname):
                raise ValueError(f'Unexpected library SONAME: {soname}')
            alias = os.path.join(env.lib_dir, soname)
            if not os.path.lexists(alias):
                os.symlink(entry.name, alias)
                print(f'Library alias: {soname} -> {entry.name}', flush=True)


