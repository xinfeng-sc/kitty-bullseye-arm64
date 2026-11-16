"""Run upstream bypy inside our container, without its Ubuntu VM wrapper."""
import argparse
import os
import pathlib
import socket
import sys
import uuid

socket.setdefaulttimeout(90)

for directory in ('/sw/t', '/sw/pkg', '/sw/dist', '/sources'):
    pathlib.Path(directory).mkdir(parents=True, exist_ok=True)
sys.path.insert(0, '/bypy')
from bypy import constants, utils

# Upstream uses os.cpu_count(), which may exceed the runner's memory budget.
constants.MAKEOPTS = '-j4'
utils.MAKEOPTS = '-j4'
constants.in_chroot.ans = True

def fail_shell(*args, **kwargs):
    raise RuntimeError('Build failed; interactive shells are disabled in CI')

utils.run_shell = fail_shell
from bypy import deps, main
from bypy.download_sources import read_deps

def download_buildable_sources():
    # The upstream downloader also fetches macOS-only inputs (including a
    # CMake archive from an expired TLS endpoint). They are unused on Linux.
    for dependency in read_deps(True):
        dependency.ensure_downloaded()

deps.ensure_downloaded = download_buildable_sources

parser = argparse.ArgumentParser()
sub = parser.add_subparsers(dest='action', required=True)
utils.setup_dependencies_parser(sub.add_parser('dependencies'))
utils.setup_program_parser(sub.add_parser('program'))
args = parser.parse_args()
os.chdir('/src')
if args.action == 'dependencies':
    deps.main(args)
else:
    # A minimal OCI image has no machine-id, unlike the target desktop OS.
    # Give this disposable test container its own identity; it is never bundled.
    machine_id = pathlib.Path('/etc/machine-id')
    if not machine_id.exists() or not machine_id.read_text().strip():
        machine_id.write_text(uuid.uuid4().hex + '\n')
    main.build_program(args)
