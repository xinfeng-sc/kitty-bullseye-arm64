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

The clean Bullseye verification step checks all ELF architectures and imported
glibc versions, resolves shared-library versions, exercises Python imports, and
starts the X11 frontend under Xvfb with software Mesa.

Artifacts are uploaded only after building; `output/` contains the verified,
renamed package, SHA256 checksum and ABI report after successful verification.

Upstream source and licenses: https://github.com/kovidgoyal/kitty/tree/v0.50.0

Dependency source URLs and checksums: `bypy/sources.json` in that source tree.
Build recipes: https://github.com/kovidgoyal/bypy/tree/3eaa9a0a425dbad0899e34e6d35a0d57fd5aa4f2
