#!/usr/bin/env bash
# bench-history.sh — record this version's benchmark rows in bench-history.csv.
#
# It ran `cyrius bench` once and kept whatever it read, until 2.8.1. `scripts/bench.py record` does the same a file at a
# time, waiting for the machine to be quiet and throwing away what was read while it was not. See
# docs/development/performance.md.
exec python3 "$(dirname "${BASH_SOURCE[0]}")/bench.py" record "$@"
