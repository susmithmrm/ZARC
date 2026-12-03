#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
set -euo pipefail

root=$(git rev-parse --show-toplevel)
out=$(realpath -m "$1")
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
scenario="$root/tests/gherkin-sil"
feature="$scenario/features/replay.feature"
node_src="$root/tests/gherkin-sil-node"
export PYTHONDONTWRITEBYTECODE=1

python -m venv "$tmp/python"
py="$tmp/python/bin/python"
"$py" -m pip install --no-deps --only-binary=:all: --require-hashes -r "$scenario/requirements.txt"
mkdir "$tmp/node"
cp -- "$node_src/package.json" "$node_src/package-lock.json" "$node_src/recorder.cjs" "$tmp/node/"
(cd "$tmp/node" && NPM_CONFIG_CACHE="$tmp/cache" npm ci --ignore-scripts --no-audit --no-fund)
cucumber="$tmp/node/node_modules/.bin/cucumber-js"

cmake -S "$root" -B "$tmp/build" -DBUILD_TESTING=OFF
cmake --build "$tmp/build" --target zarc_record
export ZARC_SIL_RECORDER="$tmp/build/zarc_record"
ZARC_SIL_TRACE="$out/behave.jsonl" "$py" -m behave --no-color "$feature" > "$out/behave.log"
ZARC_SIL_TRACE="$out/cucumber-js.jsonl" "$cucumber" --require "$tmp/node/recorder.cjs" \
  --format progress "$feature" > "$out/cucumber-js.log"

# Same changed expectation in both independent runners; the actual C binary is unchanged.
mkdir -p "$tmp/negative/features"
cp -r "$scenario/features/steps" "$tmp/negative/features/"
negative="$tmp/negative/features/replay.feature"
sed 's/0,0,0,7,7/0,0,0,7,6/' "$feature" > "$negative"
if ZARC_SIL_TRACE="$tmp/negative-behave.jsonl" "$py" -m behave --no-color "$negative" > "$out/behave-refusal.log" 2>&1; then
  echo "Behave accepted a deliberately wrong verdict" >&2
  exit 1
fi
if ZARC_SIL_TRACE="$tmp/negative-node.jsonl" "$cucumber" --require "$tmp/node/recorder.cjs" \
      --format progress "$negative" > "$out/cucumber-js-refusal.log" 2>&1; then
  echo "Cucumber.js accepted a deliberately wrong verdict" >&2
  exit 1
fi
grep -q -F 'logical vectors differ' "$out/behave-refusal.log"
grep -q -F 'logical vectors differ' "$out/cucumber-js-refusal.log"
git -C "$root" rev-parse HEAD > "$out/checkout.txt"
"$py" -m behave --version > "$out/behave-version.txt"
"$cucumber" --version > "$out/cucumber-js-version.txt"
cp "$feature" "$out/replay.feature"
python "$scenario/reconcile.py" "$root" "$out"
(cd "$out" && sha256sum -- *.jsonl *.json *.txt *.log *.feature > SHA256SUMS)
