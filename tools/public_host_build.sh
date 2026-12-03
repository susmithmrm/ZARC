# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
# Linux/GCC fixture. Takes an exact commit and a new output directory.
set -eu
export LC_ALL=C
unset CPATH C_INCLUDE_PATH GCC_EXEC_PREFIX COMPILER_PATH LIBRARY_PATH LD_LIBRARY_PATH LD_PRELOAD
if [ "$#" -ne 2 ]; then
    echo "usage: sh tools/public_host_build.sh COMMIT NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
printf '%s\n' "$1" | grep -Eq '^[0-9a-f]{40}$'
revision=$(git rev-parse --verify "$1^{commit}")
[ "$1" = "$revision" ]
mkdir -- "$2"
out=$(cd "$2" && pwd)
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
sources='src/control.c src/observation_codec.c examples/thermal/main.c tests/observation_codec_test.c'
inputs="$sources include/zarc/control.h include/zarc/observation_codec.h LICENSE THIRD_PARTY_NOTICES.md REUSE.toml"
git ls-tree "$revision" -- $inputs > "$out/source-blobs.tsv"
printf '%s\n' "$revision" > "$out/source-commit.txt"
printf '%s\n' 'core-license: MIT (LICENSE and REUSE.toml; exact copies retained)' > "$out/license-boundaries.txt"
printf '%s\n' 'host packages: separately installed; package and copyright inventory recorded below' >> "$out/license-boundaries.txt"
printf '%s\n' 'excluded: Zephyr/SDKs, QEMU, Renode, SIL Kit, browser, MDF, and other optional providers' >> "$out/license-boundaries.txt"
for path in $inputs; do
    mkdir -p "$temp/first/$(dirname "$path")"
    git show "$revision:$path" > "$temp/first/$path"
done
cp "$temp/first/LICENSE" "$temp/first/THIRD_PARTY_NOTICES.md" "$temp/first/REUSE.toml" "$out/"
cp -R "$temp/first" "$temp/second"
{
    gcc --version
    gcc -dumpmachine
    gcc -print-search-dirs
    ld --version
    readelf --version
} > "$out/host-toolchain.txt"
if command -v dpkg-query > /dev/null 2>&1 && dpkg-query -W gcc "gcc-$(gcc -dumpversion | cut -d. -f1)" binutils libc6 libc6-dev > "$out/host-resolved.txt"; then
    for package in gcc "gcc-$(gcc -dumpversion | cut -d. -f1)" binutils libc6 libc6-dev; do
        notice="/usr/share/doc/$package/copyright"
        [ -r "$notice" ]
        sha256sum "$notice" >> "$out/host-copyright-identities.sha256"
    done
    printf '%s\n' "RESOLVED: selected distro packages and copyright file identities" > "$out/package-resolution.txt"
else
    printf '%s\n' "UNRESOLVED: selected distro packages not recorded on this host" > "$out/package-resolution.txt"
    [ "${ZARC_REQUIRE_DPKG:-0}" != 1 ]
fi

for scope in first second; do
    (
        cd "$temp/$scope"
        flags='-std=c17 -O2 -g0 -Wall -Wextra -Wpedantic -Werror -Iinclude'
        gcc $flags src/control.c src/observation_codec.c examples/thermal/main.c -o zarc_demo
        gcc $flags src/control.c src/observation_codec.c tests/observation_codec_test.c -o zarc_codec_tests
        gcc $flags -M $sources > selected-compiler-dependencies.txt
        ./zarc_demo > thermal-output.txt
        ./zarc_codec_tests > codec-output.txt
        readelf -d zarc_demo > demo-dynamic.txt
        readelf -d zarc_codec_tests > codec-dynamic.txt
        readelf -l zarc_demo > demo-program-headers.txt
        readelf -l zarc_codec_tests > codec-program-headers.txt
        awk '/\(NEEDED\)/ { print $NF }' demo-dynamic.txt codec-dynamic.txt | sort -u > needed.txt
        # The selected glibc runner must not silently introduce a new linked library.
        [ "$(cat needed.txt)" = '[libc.so.6]' ]
        [ "$(wc -l < thermal-output.txt)" -eq 5 ]
        sha256sum $inputs zarc_demo zarc_codec_tests thermal-output.txt codec-output.txt > SHA256SUMS
    )
done
cmp "$temp/first/SHA256SUMS" "$temp/second/SHA256SUMS"
cp "$temp/first/SHA256SUMS" "$temp/first/"*.txt "$out/"
printf '%s\n' 'PASS: both builds and fixture outputs matched in the same recorded environment' > "$out/result.txt"
