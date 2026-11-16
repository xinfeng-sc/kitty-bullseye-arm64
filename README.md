# kitty for Debian 11 Bullseye ARM64

Builds kitty v0.50.0 and all bundled dependencies from source inside Debian 11,
using only GitHub's standard `ubuntu-24.04-arm` runner in this public repository.
No prebuilt kitty dependency bundles are used. The build pins the bypy commit.

The upstream dependency recipes and frozen-bundle layout are retained. A small
driver calls bypy inside Docker instead of launching its Ubuntu VM/chroot.
Slang's recursive Git checkout is pinned and repacked with normalized timestamps;
its Git commit, submodules and generated archive checksum accompany the package.
zlib uses the matching official GitHub release asset because zlib.net removed
the original archive URL. The upstream zlib SHA256 is preserved.
Pre-generated HTML and man-page documentation comes from the checksum-verified
official v0.50.0 source release. This avoids a circular dependency on kitten
while packaging the frozen application. The executable programs and all runtime
libraries are built from source against Bullseye.
The bundler also preserves ELF SONAME symlinks, including SQLite 3.54's
`libsqlite3.so` loader name. The exact packaging patch accompanies the artifact.

The clean Bullseye verification step checks all ELF architectures and imported
glibc versions, resolves shared-library versions, exercises Python imports, and
starts the X11 frontend under Xvfb with software Mesa.

Artifacts are uploaded only after building; `output/` contains the verified,
renamed package, SHA256 checksum and ABI report after successful verification.

Upstream source and licenses: https://github.com/kovidgoyal/kitty/tree/v0.50.0

Dependency source URLs and checksums: `bypy/sources.json` in that source tree.
Build recipes: https://github.com/kovidgoyal/bypy/tree/3eaa9a0a425dbad0899e34e6d35a0d57fd5aa4f2

## Install a verified release

Download `kitty-0.50.0-bullseye-arm64.txz` and `SHA256SUMS` from this repository's
Releases page. In the download directory:

```sh
sha256sum -c SHA256SUMS
mkdir -p "$HOME/.local/kitty-bullseye.app"
tar -xJf kitty-0.50.0-bullseye-arm64.txz -C "$HOME/.local/kitty-bullseye.app"
"$HOME/.local/kitty-bullseye.app/bin/kitty" --version
"$HOME/.local/kitty-bullseye.app/bin/kitty"
```

The target must be a Debian 11 ARM64 graphical system with its normal X11 or
Wayland, OpenGL/EGL, fontconfig and D-Bus libraries installed. No system glibc
upgrade is required. The bundle includes its own Python and major dependencies.

## Rebuild

Run the `Bullseye ARM64` workflow manually or push to `main`. It uses only the
standard ARM64 runner. All source and dependency caches are specific to this
Bullseye build. The output directory contains the ABI report and source manifest
as well as the verified archive and checksum when verification succeeds.
