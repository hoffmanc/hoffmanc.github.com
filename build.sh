#!/bin/bash

export PS4='+[$EPOCHREALTIME] '
set -ex

git co publish
git reset --hard dev

find . -name '*html' | sort -u | while read f;
do
  cat header.html $f footer.html > $f.tmp
  mv $f.tmp $f
done

echo "commit? [y/N]"
if [[ `read` == "y" ]]
then
  find . -name '*html' | xargs git add
  git commit "publish"
else
  exit
fi

echo "push? [y/N]"
[[ `read` == "y" ]] && git push origina publish
