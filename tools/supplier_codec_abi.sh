# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
# Compile the original C implementation and consume it from a separate C++17 unit.
set -eu
export LC_ALL=C
if [ "$#" -ne 2 ]; then
    echo "usage: sh tools/supplier_codec_abi.sh EXPECTED_MACHINE NEW_OUTPUT_DIR" >&2
    exit 2
fi
machine=$(uname -m)
[ "$machine" = "$1" ] || { echo "unexpected runner machine: $machine" >&2; exit 2; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo 'tracked changes are present' >&2; exit 2; }
mkdir -- "$2"
out=$(cd "$2" && pwd)
cc=${CC:-cc}
cxx=${CXX:-c++}
ar=${AR:-ar}
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
{
    printf 'machine=%s\n' "$machine"
    git rev-parse HEAD
    "$cc" --version
    "$cc" -dumpmachine
    "$cxx" --version
    "$cxx" -dumpmachine
    "$ar" --version
} > "$out/build-context.txt"
[ "$("$cc" -dumpmachine)" = "$("$cxx" -dumpmachine)" ]
"$cc" -std=c17 -Wall -Wextra -Wpedantic -Werror -Iinclude -c src/observation_codec.c -o "$temp/observation_codec.o"
"$ar" rcs "$temp/libzarc_codec.a" "$temp/observation_codec.o"
"$cc" -std=c17 -Wall -Wextra -Wpedantic -Werror -Iinclude -c tests/supplier_codec_abi_probe.c -o "$temp/probe.o"
"$cxx" -std=c++17 -Wall -Wextra -Wpedantic -Werror -Iinclude tests/supplier_codec_cpp.cpp \
    "$temp/probe.o" "$temp/libzarc_codec.a" -o "$temp/codec-fixture"
"$temp/codec-fixture" > "$out/contract-results.txt"
sha256sum include/zarc/control.h include/zarc/observation_codec.h src/observation_codec.c \
    tests/supplier_codec_abi_probe.c tests/supplier_codec_cpp.cpp tools/supplier_codec_abi.sh > "$out/source.sha256"
(cd "$temp" && sha256sum libzarc_codec.a codec-fixture) > "$out/binary.sha256"
cat "$out/contract-results.txt"
