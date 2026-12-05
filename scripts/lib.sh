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
    ./ publish/
}

function gen {
  while IFS= read -r -d '' file; do
    if [[ "$(dirname "$file")" == *"templates"* ]]; then
      continue
    fi

    origfile=`echo "$file" | sed 's@publish/@@'`
    pubdate=`git log -1 --format=%cd --date=iso -- "$origfile"`
    echo "<div class=\"pubdate\">Last edited: <time datetime=\"$pubdate\">$pubdate</time></div>" > /tmp/publine

    tmp="${file}.tmp"
    cat publish/templates/header.html "$file" /tmp/publine publish/templates/footer.html > "$tmp"
    mv "$tmp" "$file"
  done < <(find publish -type f -name '*.html' -print0)
}

function list {
  local ltype=$1
  cat templates/header.html \
    $ltype/index.html \
    templates/footer.html > publish/$ltype/index.html
  scripts/list_gen.py $ltype
}
