"""Run upstream bypy inside our container, without its Ubuntu VM wrapper."""

import argparse
import difflib
import os
import pathlib
import socket
import sys
import uuid
import subprocess
import threading
import time

socket.setdefaulttimeout(90)

for directory in ("/sw/t", "/sw/pkg", "/sw/dist", "/sources"):
    pathlib.Path(directory).mkdir(parents=True, exist_ok=True)
sys.path.insert(0, "/bypy")
from bypy import constants, utils

# Upstream uses os.cpu_count(), which may exceed the runner's memory budget.
constants.MAKEOPTS = "-j4"
utils.MAKEOPTS = "-j4"
constants.in_chroot.ans = True


def fail_shell(*args, **kwargs):
    raise RuntimeError("Build failed; interactive shells are disabled in CI")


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
sub = parser.add_subparsers(dest="action", required=True)
utils.setup_dependencies_parser(sub.add_parser("dependencies"))
utils.setup_program_parser(sub.add_parser("program"))
args = parser.parse_args()
os.chdir("/src")
if args.action == "dependencies":
    deps.main(args)
else:
    # --- begin fcitx4 patch injection ---
    def find_kitty_source():
        for p in pathlib.Path("/src").rglob("glfw/ibus_glfw.c"):
            return p.parent.parent
        return None

    def patch_worker():
        deadline = time.time() + 1800  # 最多等 30 分钟
        while time.time() < deadline:
            src = find_kitty_source()
            if src:
                patch_file = "/pipeline/fcitx4-0.50-full.patch"
                marker = src / "glfw/fcitx_glfw.c"
                if not marker.exists():
                    print("Applying fcitx4 patch in", src, flush=True)
                    subprocess.run(
                        ["patch", "-p1", "--batch", "-i", patch_file],
                        cwd=src,
                        check=True,
                    )
                    print("fcitx4 patch applied", flush=True)
                else:
                    print("fcitx4 patch already applied in", src, flush=True)
                pathlib.Path("/pipeline/PATCH_APPLIED").write_text("ok\n")
                return
            time.sleep(2)
        print("ERROR: kitty source not found for fcitx4 patch", flush=True)

    threading.Thread(target=patch_worker, daemon=True).start()
    # --- end fcitx4 patch injection ---
    # Preserve loader aliases when upstream copies a versioned library file.
    # SQLite 3.54's copied .so.0 has no SONAME; its consumer needs libsqlite3.so.
    bundle_source = pathlib.Path("/src/bypy/linux/__main__.py")
    original = bundle_source.read_text()
    helper = pathlib.Path("/pipeline/soname-links.py").read_text()
    assert original.count("    copy_libs(env)\n") == 1
    assert original.count("def add_ca_certs(") == 1
    patched = original.replace("def add_ca_certs(", helper + "def add_ca_certs(", 1)
    patched = patched.replace(
        "    copy_libs(env)\n", "    copy_libs(env)\n    ensure_soname_links(env)\n", 1
    )
    bundle_source.write_text(patched)
    pathlib.Path("/pipeline/output/BUNDLING-PATCH.diff").write_text(
        "".join(
            difflib.unified_diff(
                original.splitlines(True),
                patched.splitlines(True),
                fromfile="a/bypy/linux/__main__.py",
                tofile="b/bypy/linux/__main__.py",
            )
        )
    )
    # A minimal OCI image has no machine-id, unlike the target desktop OS.
    # Give this disposable test container its own identity; it is never bundled.
    machine_id = pathlib.Path("/etc/machine-id")
    if not machine_id.exists() or not machine_id.read_text().strip():
        machine_id.write_text(uuid.uuid4().hex + "\n")
    main.build_program(args)
    if not pathlib.Path("/pipeline/PATCH_APPLIED").exists():
        raise SystemExit("ERROR: fcitx4 patch was not applied before build finished")
