"""Run upstream bypy inside our container, without its Ubuntu VM wrapper."""
import argparse
import os
import pathlib
import sys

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

parser = argparse.ArgumentParser()
sub = parser.add_subparsers(dest='action', required=True)
utils.setup_dependencies_parser(sub.add_parser('dependencies'))
utils.setup_program_parser(sub.add_parser('program'))
args = parser.parse_args()
os.chdir('/src')
if args.action == 'dependencies':
    deps.main(args)
else:
    main.build_program(args)
