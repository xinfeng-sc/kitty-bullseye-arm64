FROM debian:bullseye
ENV DEBIAN_FRONTEND=noninteractive
RUN sed -i 's|http://deb.debian.org/debian-security|http://archive.debian.org/debian-security|g' /etc/apt/sources.list \
    && printf 'Acquire::Check-Valid-Until "false";\nAcquire::Retries "5";\n' > /etc/apt/apt.conf.d/99bullseye-archive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl git xz-utils zstd unzip \
    autoconf automake libtool gettext bison flex pkg-config nasm chrpath patchelf patch \
    python3 python3-pip libssl-dev zlib1g-dev libbz2-dev libffi-dev liblzma-dev \
    libsqlite3-dev libncurses-dev libreadline-dev uuid-dev libmount-dev \
    libxcursor-dev libxrandr-dev libxi-dev libxinerama-dev libgl1-mesa-dev \
    libx11-xcb-dev libxcb-xkb-dev libfontconfig1-dev libdbus-1-dev libsystemd-dev \
    libxkbcommon-x11-dev libegl1-mesa-dev libwayland-dev libexpat1-dev \
    xkb-data fonts-dejavu-core locales file binutils sudo zsh rsync
RUN curl -fL --retry 5 https://www.python.org/ftp/python/3.12.12/Python-3.12.12.tar.xz -o /tmp/python.tar.xz \
    && mkdir /tmp/bootstrap-python && tar -xJf /tmp/python.tar.xz -C /tmp/bootstrap-python --strip-components=1 \
    && cd /tmp/bootstrap-python && ./configure --prefix=/opt/bootstrap \
    && make -j4 && make install \
    && rm -rf /tmp/bootstrap-python /tmp/python.tar.xz
ENV PATH=/opt/bootstrap/bin:/usr/local/go/bin:$PATH
RUN python3.12 -m pip install --no-cache-dir \
    'cmake==3.31.10' 'meson==1.9.1' 'ninja==1.13.0' certifi packaging setuptools wheel
RUN curl -fL --retry 5 https://go.dev/dl/go1.26.11.linux-arm64.tar.gz -o /tmp/go.tar.gz \
    && tar -C /usr/local -xzf /tmp/go.tar.gz && rm /tmp/go.tar.gz
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 BYPY_ARCH=linux-arm64
RUN apt-get install -y --no-install-recommends gperf
RUN curl -fL --retry 5 https://ftp.gnu.org/gnu/libtool/libtool-2.4.7.tar.xz -o /tmp/libtool.tar.xz \
    && mkdir /tmp/build-libtool && tar -xJf /tmp/libtool.tar.xz -C /tmp/build-libtool --strip-components=1 \
    && cd /tmp/build-libtool && ./configure --prefix=/usr/local \
    && make -j4 && make install && rm -rf /tmp/build-libtool /tmp/libtool.tar.xz
ENV ACLOCAL_PATH=/usr/local/share/aclocal
RUN mkdir -p /pipeline
COPY fcitx4-0.50-full.patch /pipeline/
WORKDIR /src
