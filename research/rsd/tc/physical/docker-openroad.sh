#!/usr/bin/env bash
# A headless, scratch-only alternative to a preinstalled OpenROAD binary.
# Run in the same scratch directory as prepare.sh.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
image=debian:bookworm-slim
mkdir -p debs
fetch() {
    local sha=$1 url=$2 file=$3
    if ! test -f "$file"; then curl -fsSL --retry 3 "$url" -o "$file"; fi
    echo "$sha  $file" | shasum -a 256 -c -
}
fetch a3918391a20ee817ed40f2f4d75d9c32950155e4602aafd2c03d63ab4f49279c \
    https://github.com/Precision-Innovations/OpenROAD/releases/download/2024-12-14/openroad_2.0-17598-ga008522d8_amd64-debian11.deb debs/openroad.deb
while read -r sha file; do
    fetch "$sha" "https://deb.debian.org/debian/$file" "debs/${file##*/}"
done < "$src/debian.sha256"
docker run --rm --network=none --cpus=1 --memory=1g --read-only -v "$PWD:/work" -w /work "$image" \
    sh -ec 'mkdir -p x86; for f in debs/*.deb; do dpkg -x "$f" x86; done'
cat > local-openroad <<'SH'
#!/bin/sh
set -e
exec docker run --rm -i --network=none --cpus=1 --memory=3200m --read-only -v "$(pwd):/work" -w /work debian:bookworm-slim sh -c '
export TCL_LIBRARY=/work/x86/usr/share/tcltk/tcl8.6
export TCLLIBPATH=/work/x86/usr/lib/tcltk/x86_64-linux-gnu/tclreadline2.3.8
export OMP_NUM_THREADS=1
exec ./x86/lib/x86_64-linux-gnu/ld-2.31.so --library-path /work/x86/lib/x86_64-linux-gnu:/work/x86/usr/lib/x86_64-linux-gnu:/work/x86/usr/lib/:/work/x86/opt/or-tools/lib /work/x86/usr/bin/openroad "$@"' road "$@"
SH
chmod +x local-openroad
./local-openroad -version
