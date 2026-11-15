#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
sed -i 's|http://deb.debian.org/debian-security|http://archive.debian.org/debian-security|g' /etc/apt/sources.list
printf 'Acquire::Check-Valid-Until "false";\nAcquire::Retries "5";\n' > /etc/apt/apt.conf.d/99bullseye-archive
apt-get update
apt-get install -y --no-install-recommends python3 binutils xz-utils \
    libfontconfig1 libdbus-1-3 libgl1 libegl1 libx11-xcb1 libxcb-xkb1 \
    libxcursor1 libxrandr2 libxi6 libxinerama1 libxkbcommon-x11-0 \
    libstdc++6 libsystemd0 fonts-dejavu-core xkb-data xvfb xauth
test "$(uname -m)" = aarch64
test "$(getconf GNU_LIBC_VERSION)" = 'glibc 2.31'
mkdir /tmp/package
tar -xJf /pipeline/state/dist/kitty-0.50.0-arm64.txz -C /tmp/package
python3 /pipeline/verify-elf.py /tmp/package > /pipeline/output/abi-report.txt
cat /pipeline/output/abi-report.txt
export PATH=/tmp/package/bin:$PATH
kitty --version
kitten --version
kitty +runpy 'import ctypes, math, ssl, sqlite3; assert math.hypot(3,4) == 5; print(ssl.OPENSSL_VERSION, sqlite3.sqlite_version)'
# Runs the actual graphical frontend with Bullseye's software-rendered Mesa.
xvfb-run -a env LIBGL_ALWAYS_SOFTWARE=1 kitty --config NONE \
    -o linux_display_server=x11 sh -c 'printf "Bullseye ARM64 terminal works\n"; sleep 2'
cp /pipeline/state/dist/kitty-0.50.0-arm64.txz /pipeline/output/kitty-0.50.0-bullseye-arm64.txz
cd /pipeline/output
sha256sum kitty-0.50.0-bullseye-arm64.txz > SHA256SUMS
