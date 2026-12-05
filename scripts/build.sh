#!/usr/bin/env bash
set -euo pipefail

source scripts/lib.sh

clean
copy
gen
list books
list feelies
