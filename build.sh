#!/bin/bash

export PS4='+[$EPOCHREALTIME] '
set -ex

git rebase main
git checkout main
git reset --hard dev

find . -name '*html' | while read f;
do
  cat header.html $f footer.html > $f.tmp
  mv $f.tmp $f
done

find . -name '*html' | xargs git add
git commit "publish"

echo "push? [y/N]"
[[ `read p` == "y" ]] && git push origina publish
