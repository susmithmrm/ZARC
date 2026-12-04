# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
# Compile a reference host fixture, not a shutdown or physical reset test.
set -eu
[ "$#" -eq 1 ] || { echo "usage: sh tools/thermal_lifecycle_evidence.sh NEW_OUTPUT_DIR" >&2; exit 2; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo 'tracked changes are present' >&2; exit 2; }
cc=${CC:-cc}
mkdir -- "$1"
out=$(cd "$1" && pwd)
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
"$cc" -std=c17 -Wall -Wextra -Wpedantic -Werror -Iinclude src/control.c tests/thermal_lifecycle_evidence.c -o "$temp/lifecycle"
"$temp/lifecycle" > "$out/observed.txt"
git rev-parse HEAD > "$out/checkout.txt"
"$cc" --version > "$out/compiler.txt"
sha256sum src/control.c include/zarc/control.h tests/thermal_lifecycle_evidence.c tools/thermal_lifecycle_evidence.sh > "$out/inputs.sha256"
(cd "$temp" && sha256sum lifecycle) > "$out/executable.sha256"
cat "$out/observed.txt"
