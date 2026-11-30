#!/bin/bash

export PS4='+[$EPOCHREALTIME] '
set -ex

git co publish
git reset --hard dev

find . -name '*html' | while read f;
do
  cat header.html $f footer.html > $f.tmp
  mv $f.tmp $f
done

find . -name '*html' | xargs git add

echo "commit? [y/N]"
[[ `read` == "y" ]] && git commit "publish"

echo "push? [y/N]"
[[ `read` == "y" ]] && git push origina publish
