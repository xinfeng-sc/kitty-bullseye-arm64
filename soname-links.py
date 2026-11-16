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
        for line in dynamic.splitlines():
            if '(SONAME)' in line:
                soname = line.split('[', 1)[1].split(']', 1)[0]
                if soname != os.path.basename(soname):
                    raise ValueError(f'Unexpected library SONAME: {soname}')
                alias = os.path.join(env.lib_dir, soname)
                if not os.path.lexists(alias):
                    os.symlink(entry.name, alias)
                    print(f'Library alias: {soname} -> {entry.name}', flush=True)
                break


