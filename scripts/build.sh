#!/usr/bin/env bash
set -euo pipefail

function clean {
  # Run from the repository root.
  rm -rf publish
  mkdir -p publish

  # Avoid GitHub Pages' default Jekyll processing.
  touch publish/.nojekyll
}

function copy {
  # Copy the checked-out site, including downloaded LFS files.
  # Exclude Git metadata and the output directory itself.
  rsync -a \
    --exclude='/.git/' \
    --exclude='/publish/' \
    --exclude='/templates/' \
    ./ publish/
}

function gen {
  find publish -type f -name '*.html' | while read file
  do
    scripts/gen.py $file
    if [[ $file != "publish/links/index.html" ]]
    then
        scripts/links_gen.py $file
    fi
  done
}

function list_gen {
  local ltype=$1
  scripts/list_gen.py $ltype
}

clean
copy
gen
list_gen books
list_gen feelies
